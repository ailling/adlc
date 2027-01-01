"""Keep an agent inside its role: Claude Code runs this before every Bash command of an agent in .claude/agents/.

It gets the command as JSON. Exit code 2 refuses it, and the agent reads the reason. Why a script: `tools:` in an agent
file can only give or take Bash as a whole. This stops mistakes. It is not a lock: see guide/agents.md, "What the limits are worth".
"""
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

READ = [r"git (log|show|diff|status|fetch|branch --show-current|ls-remote|rev-parse|merge-base)\b", r"gh (pr|issue|run|release) (list|view)\b",
        r"gh pr (diff|checks)\b", r"task env:show$", r"task pr:check\b", r"(ls|cat|head|tail|wc|grep)\b"]
# A comment has to say that an agent wrote it: everything on GitHub is posted with your account
COMMENT = r"""gh {} comment ['"]?(\d+|https://github\.com/[\w.-]+/[\w.-]+/{}/\d+)['"]? --body ['"]🤖"""
# These roles may only do what is listed
ONLY = {
    "reviewer": [*READ, r"task (test|lint)$", COMMENT.format("pr", "pull")],
    "qa": [*READ, r"task test$", r"curl -s http://localhost:800[1-4](/health|/version)?/?$", COMMENT.format("issue", "issues")],
    "release-manager": [*READ, r"task wait:image -- v[\d.]+(-(dev|rc)\.\d+)?$", COMMENT.format("issue", "issues")],
}
SHARED = r"(main|dev|release/.*)$"


def one_command(text):
    """True if this is one plain command: nothing that starts a second one, or writes a file."""
    quote = ""
    for char in text:
        if quote == "'":
            quote = "" if char == "'" else quote
        elif char in "\\`$":
            return False
        elif quote:
            quote = "" if char == '"' else quote
        elif char in "'\"":
            quote = char
        elif char in ";&|<>()\n":
            return False
    # options with which git writes a file or starts a program; git also takes them shortened
    options = [w.split("=")[0] for w in text.split() if w.startswith("--")]
    return not quote and not any(len(o) > 3 and full.startswith(o) for o in options for full in ("--output", "--upload-pack", "--exec", "--ext-diff"))


def commands(text):
    """Split a line into its commands, each a list of words. Text in quotes stays one word, so a commit message is never taken for a command."""
    text = re.sub(r"(<<-?\s*(['\"]?)(\w+)\2[^\n]*)\n.*?\n\s*\3(?=\n|$)", r"\1", text, flags=re.DOTALL)  # what a file gets with <<'PY'
    words = shlex.shlex(text, posix=True, punctuation_chars=";&|()\n")
    words.whitespace, words.whitespace_split, words.commenters = " \t", True, ""
    found = [[]]
    for word in words:
        if word and not word.strip(";&|()\n"):
            found.append([])
        elif found[-1] or not re.match(r"\w+=|(then|do|else|if|time|env|!|\{)$", word):  # these can stand before a command
            found[-1].append(word)
    return [c for c in found if c]


def git(folder, *arguments):
    if not folder.is_dir():
        return ""
    return subprocess.run(["git", *arguments], check=False, cwd=folder, capture_output=True, text=True).stdout.strip()


def refuse_engineer(text, folder):
    """The engineer may do anything but what belongs to another role."""
    try:
        todo = commands(text)
    except ValueError:
        return "cannot read this line, a quote is not closed. Leave out comments with an apostrophe, or split it"
    on = {}  # the branch of a folder, after a "git switch" earlier in the same line
    for tool, *rest in todo:
        words = [w for w in rest if not w.startswith("-")]
        if tool == "cd" and words:
            folder = folder / Path(words[0]).expanduser()
        elif tool == "gh":
            if words[:2] in (["pr", "merge"], ["pr", "review"]) or (words[:1] == ["api"] and any("merge" in w for w in words)):
                return "merging and approving is for a person"
            if words[:1] == ["release"] and words[1:2] not in (["list"], ["view"]) or words[:2] == ["workflow", "run"]:
                return "GitHub makes the version tags, a person starts a release"
        elif tool == "task":
            line = " ".join(rest)
            if re.search(r"(^| )(deploy|setup:(walkthrough|runner|linear)|walkthrough:\w+|linear:\w+|runner:\w+|(ci:runner|pr:auto-delete)(:| -- )\w+)( |$)", line.split(" -- --")[0]):
                return "deploys and settings are for a person"
        elif tool == "git":
            where = folder
            while rest and rest[0] in ("-C", "-c"):
                where = where / Path(rest[1]).expanduser() if rest[0] == "-C" else where
                rest = rest[2:]
            action, rest = (rest or [""])[0], rest[1:]
            words = [w for w in rest if not w.startswith("-")]
            if action == "tag" and any(re.match(r"v?\d", w) for w in words) and not {"-l", "--list"} & set(rest):
                return "GitHub makes the version tags"
            if action in ("switch", "checkout") and "--" not in rest and words:
                # a new branch, or one that exists: "git checkout <file>" stays on the same one
                new = any(re.match(r"-[cCbB]$|--(create|orphan)", w) for w in rest)
                if new or git(where, "for-each-ref", f"refs/heads/{words[0]}", f"refs/remotes/origin/{words[0]}"):
                    on[where.resolve()] = words[0]
            if action == "push":
                if any(re.match(r"-[a-zA-Z]*f|--force($|=)|\+", w) for w in rest):
                    return "a forced push only with --force-with-lease"
                targets = [re.sub(r"^refs/heads/", "", w.split(":")[-1]) for w in words]
                if {"--tags", "--follow-tags", "--mirror", "--all"} & set(rest) or any(re.match(r"refs/tags/|v?\d+\.\d", t) for t in targets):
                    return "GitHub makes the version tags. Push only your own branch"
                if any(re.match(SHARED, t) for t in targets):
                    return "push only your own branch"
            if action in ("push", "commit", "merge", "cherry-pick", "revert"):
                branch = on.get(where.resolve()) or git(where, "branch", "--show-current")
                if re.match(SHARED, branch):
                    return f"that is on {branch}, which is everybody's. Use a branch of your own"
    return ""


def refuse(role, command, folder):
    if re.search(r"\.env\b", command):
        return "no role reads or changes .env files"
    if role == "engineer":
        return refuse_engineer(command, folder)
    if not one_command(command):
        return "give one plain command at a time, without | ; & > $ or a backslash. Read long output as it is"
    if not any(re.match(pattern, command) for pattern in ONLY[role]):
        return "this role only reads, and advises. If this command is needed, name it in your report: a person or another role runs it"
    return ""


try:
    asked = json.load(sys.stdin)
    reason = refuse(sys.argv[1], asked["tool_input"]["command"].strip(), Path(asked.get("cwd") or "."))
except Exception as error:  # noqa: BLE001 - whatever it is: an exit code other than 2 would let the command through
    reason = f"the check of this role is broken: {error!r}"
if reason:
    sys.exit(print(f"Refused for this role: {reason}.", file=sys.stderr) or 2)
