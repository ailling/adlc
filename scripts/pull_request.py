"""Write a pull request description, and check that VERSION is right. Used by the tasks in tasks/pull-request.yml.

It is Python and not a task because it asks questions, reads the template and compares versions.
The headings and the questions come from .github/pull_request_template.md, so there is one place to change them.
The reason, and what "done" means, come from the file in tickets-to-import/ with the same "Tracker:" id.
"""
import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

TEMPLATE = ".github/pull_request_template.md"
COMMIT = re.compile(r"^(\w+)(?:\(([^)]*)\))?(!)?: ")
PARTS = ["none", "patch", "minor", "major"]  # small to big
BUMP = {"feat": "minor", "fix": "patch", "perf": "patch"}  # every other type: none
QUESTIONS = {"why": "Why", "what": "What changed", "checked": "How it was checked", "risk": "Risk and undo"}
END = "<!-- end of the commits -->"
MOST = 50  # commits to list; the counts are always about all of them


def run(*command, text=None, ok=True):
    result = subprocess.run(command, check=False, input=text, capture_output=True, text=True)
    if ok and result.returncode:
        sys.exit(f"{' '.join(command[:3])} failed: {(result.stderr or result.stdout).strip()}")
    return result.stdout.strip() if result.returncode == 0 else ""


# ---- the version

def kind(subject):
    found = COMMIT.match(subject)
    return found[1] if found else "other"


def bump(message):
    """Which part of the version this commit message asks for."""
    found = COMMIT.match(message)
    if (found and found[3]) or re.search(r"^BREAKING[ -]CHANGE: ", message, re.MULTILINE):
        return "major"
    return BUMP.get(kind(message), "none")


def biggest(messages):
    return max((bump(m) for m in messages), key=PARTS.index, default="none")


def commits(span):
    """(short hash, whole message) of each commit, oldest first. Merge commits do not count."""
    out = run("git", "log", "--no-merges", "--reverse", "--format=%h%x1f%B%x1e", span)
    return [tuple(c.strip().split("\x1f")) for c in out.split("\x1e") if c.strip()]


def version_in(ref):
    return run("git", "show", f"{ref}:VERSION", ok=False)


def last_release(target):
    """The highest release on this branch or on main: main can have one that did not come back into dev yet."""
    refs = [target, *run("git", "rev-parse", "-q", "--verify", "origin/main", ok=False).split()]
    tags = {t[1:] for ref in refs for t in run("git", "tag", "--merged", ref, "--list", "v*").split() if re.fullmatch(r"v\d+\.\d+\.\d+", t)}
    if not tags:
        sys.exit(f"no release tag (vX.Y.Z) found on {target}")
    return max(tags, key=lambda v: [int(n) for n in v.split(".")])


def add(version, part):
    major, minor, patch = map(int, version.split("."))
    return {"none": version, "patch": f"{major}.{minor}.{patch + 1}", "minor": f"{major}.{minor + 1}.0", "major": f"{major + 1}.0.0"}[part]


def summary(ref, branch, base, title):
    """The two generated parts of the description, {heading: text}, and the warnings that are in them."""
    target, warnings = f"origin/{base}", []
    mine = commits(f"{target}..{ref}")
    if not mine:
        sys.exit(f"{branch} has no commits that {base} on GitHub does not have")
    messages = [m for _, m in mine]
    squash = branch != "main" and not branch.startswith("release/")  # a release and a back-merge keep all their commits
    if squash and len(mine) == 1 and bump(title) != bump(messages[0]):
        # GitHub takes the message of the commit then, not the title
        warnings.append(f"The title asks for {bump(title)}, but the only commit asks for {bump(messages[0])}, and the squash can keep either one. Make them agree.")
    elif squash and PARTS.index(bump(title)) < PARTS.index(biggest(messages)):
        warnings.append(f"The title asks for {bump(title)}, but a commit asks for {biggest(messages)}. After the squash only the title is left.")

    release = last_release(target)
    part = biggest([m for _, m in commits(f"v{release}..{target}")] + messages + [title])
    wanted = add(release, part)
    before, start, own = version_in(target), version_in(run("git", "merge-base", target, ref)), version_in(ref)
    after = before if own == start else own  # what VERSION says once this is merged
    if after != wanted:
        warnings.append(f"The commits lead to {wanted}, but `VERSION` says {after or 'nothing'}. Either the file is wrong, or the type of a commit is.")

    count = Counter(kind(m) for m in messages)
    version = ["| Type | Commits | Asks for |", "|---|---|---|"]
    for k in sorted(count, key=lambda k: (-PARTS.index(BUMP.get(k, "none")), k)):
        version.append(f"| {k if k != 'other' else 'other: not a conventional commit'} | {count[k]} | {biggest(m for m in messages if kind(m) == k)} |")
    version += ["", "| | |", "|---|---|",
                f"| Last release | {release} |",
                f"| Biggest change on `{base}` since then, with this one | {part} |",
                f"| **Recommended**, from the commits | **{wanted}** |",
                f"| **`VERSION`** on `{base}` after this merge | **{after or 'nothing'}** (now {before or 'nothing'}) |", ""]
    if warnings:
        version += ["> ⚠️ **A person has to look at this before the merge.** An agent may not settle it.", *(f"> - {w}" for w in warnings)]
    else:
        version.append("✅ They agree.")

    # newest first, like git log. No backticks: GitHub makes a link of a bare hash
    log = [f"- {h} {m.splitlines()[0]}" for h, m in reversed(mine)]
    if len(log) > MOST:
        log = [*log[:MOST], f"- ... and {len(log) - MOST} older ones"]
    if squash and len(mine) > 1:
        log = [f"The squash makes one commit of these {len(mine)}, with the title of this pull request.", "", *log]
    return {"Version": "\n".join(version), "Commits": "\n".join(log)}, warnings


def test_report(base):
    """(the report on the tests of the files in this folder, whether they all passed)"""
    result = subprocess.run([sys.executable, "scripts/test_report.py", "--base", f"origin/{base}"], check=False, stdout=subprocess.PIPE, text=True)
    if not result.stdout:
        sys.exit("no test report, so nothing was sent to GitHub")
    return result.stdout.strip(), result.returncode == 0


def as_text(parts):
    return "\n\n".join(f"## {heading}\n\n{text}" for heading, text in parts.items())


# ---- the description

def section(body, heading, text):
    """Put text under this heading, up to the next heading or the end mark; what a person wrote below that mark stays."""
    new = f"## {heading}\n\n{text}\n\n"  # goes in through a function, so that a backslash in it stays as it is
    done, found = re.subn(rf"^## {heading}\n.*?(?=^## |^{END}|\Z)", lambda _: new, body, flags=re.MULTILINE | re.DOTALL)
    if found:
        return done
    above = re.search(r"^## Commits\n", body, re.MULTILINE)  # the commits stay last
    at = above.start() if above else len(body)
    return f"{body[:at].rstrip()}\n\n{new}{body[at:]}"


def is_empty(body, heading):
    found = re.search(rf"^## {heading}\n(.*?)(?=^## |\Z)", body, re.MULTILINE | re.DOTALL)
    return not found or not re.sub(r"<!--.*?-->|^Ticket: .*", "", found[1], flags=re.MULTILINE | re.DOTALL).strip()


def ask(question, default="", needed=True):
    while True:
        answer = input(f"{question}{f' [{default}]' if default else ''}\n> ").strip() or default
        if answer or not needed:
            return answer
        print("This one is needed.")


def read_ticket(tracker):
    """(file, summary, list of "done when") of the ticket with this id in its Tracker line, or nothing."""
    for f in sorted(Path("tickets-to-import").glob("*.txt")):
        text = f.read_text(encoding="utf-8")
        if tracker and re.search(rf"^Tracker: {tracker}$", text, re.MULTILINE):
            parts = dict(re.findall(r"^(SUMMARY|DONE WHEN)\n(.*?)(?=\n\n[A-Z ]+\n|\Z)", text, re.MULTILINE | re.DOTALL))
            return f, parts.get("SUMMARY", "").strip(), re.findall(r"^- (.*(?:\n  .*)*)", parts.get("DONE WHEN", ""), re.MULTILINE)
    return None, "", []


def guess_base(branch):
    if branch.startswith(("hotfix/", "release/")) or not run("git", "rev-parse", "-q", "--verify", "origin/dev", ok=False):
        return "main"
    return "dev"


def best_title(base, ref):
    """The first commit with the biggest change: usually what the pull request is about."""
    subjects = [m.splitlines()[0] for _, m in commits(f"origin/{base}..{ref}")]
    return max(subjects, key=lambda s: PARTS.index(bump(s)), default="")


def open_pull(branch):
    return next(iter(json.loads(run("gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number,title,body,baseRefName"))), None)


def do_summary(a):
    branch = a.branch or run("git", "branch", "--show-current")
    # a branch you name: as it is on GitHub, because your local copy can be older
    ref = "HEAD"
    if a.branch:
        ref = f"origin/{branch}" if run("git", "rev-parse", "-q", "--verify", f"origin/{branch}", ok=False) else branch
    base = a.base or guess_base(branch)
    print(as_text(summary(ref, branch, base, a.title or best_title(base, ref))[0]))


def title_problem(title, number=9999):
    """What commitlint has against this title, or nothing. With the number that GitHub adds in a squash, because it counts for the length."""
    if not Path("node_modules/.bin/commitlint").exists():
        sys.exit("commitlint is missing: run task setup first")
    refused = subprocess.run(["npx", "--no", "--", "commitlint"], check=False, input=f"{title} (#{number})", capture_output=True, text=True)
    return f"the title is not a good commit message (guide/commit-messages.md):\n{(refused.stdout or refused.stderr).strip()}" if refused.returncode else ""


def do_check(a):
    if not a.branch:
        sys.exit("which one? task pr:check -- <branch>")
    pull = open_pull(a.branch) or sys.exit(f"no open pull request for {a.branch}")
    parts, warnings = summary(f"origin/{a.branch}", a.branch, pull["baseRefName"], pull["title"])
    print(f"#{pull['number']} {pull['title']}\n\n{as_text(parts)}\n")
    problem = title_problem(pull["title"], pull["number"])
    if problem:
        print(f"❌ {problem}")
    if warnings:
        print("⚠️ The version needs a person: see the warning above.")
    if problem or warnings:
        sys.exit(1)
    print("The number follows from the types. Whether the types are honest is for you to judge: read the change.")


def do_open(a):
    branch = run("git", "branch", "--show-current")
    if branch in ("", "main", "dev"):
        sys.exit("be on the branch of your change first, not on main or dev")
    person = sys.stdin.isatty()
    if not a.dry_run and run("git", "rev-parse", "HEAD") != run("git", "rev-parse", "-q", "--verify", f"origin/{branch}", ok=False):
        sys.exit("GitHub does not have your last commit yet: git push -u origin HEAD")
    pull = None if a.dry_run else open_pull(branch)
    given = {k: getattr(a, k) for k in QUESTIONS if getattr(a, k)}

    if pull:  # it exists: only bring it up to date
        base, title = a.base or pull["baseRefName"], a.title or pull["title"]
    else:
        base = a.base or (ask("Merge into", guess_base(branch)) if person else guess_base(branch))
        title = a.title or best_title(base, "HEAD")
        if person and not a.title:
            title = ask("Title", title)
    if problem := title_problem(title, pull["number"] if pull else 9999):
        sys.exit(problem)
    generated, warnings = summary("HEAD", branch, base, title)
    generated["Tests"], passed = test_report(base)

    template = Path(TEMPLATE).read_text(encoding="utf-8")
    body = pull["body"].replace("\r\n", "\n") if pull else re.sub(r"\A<!--.*?-->\s*", "", template, flags=re.DOTALL)
    if pull:
        body = body.replace("- [x]", "- [ ]")  # what was reviewed has changed
    missing = [k for k in QUESTIONS if k not in given and is_empty(body, QUESTIONS[k])]
    ticket = re.search(r"APP-\d+", " ".join([*re.findall(r"^Ticket: .*", body, re.MULTILINE), title, branch]))
    ticket = ticket[0] if ticket else (ask("Ticket (APP-n, or Enter for none)", needed=False) if person and "why" in missing else "")
    file, reason, done = read_ticket(ticket)
    if reason and "why" in missing:
        given["why"] = reason
        missing.remove("why")
    if missing and not person:
        sys.exit("missing, and there is nobody to ask: " + ", ".join(f"--{k}" for k in missing))
    for k in missing:
        hint = re.search(rf"^## {QUESTIONS[k]}\n<!-- (.*?) -->", template, re.MULTILINE | re.DOTALL)
        given[k] = ask(f"\n{QUESTIONS[k]}? {hint[1] if hint else ''}")
    if "why" in given:
        given["why"] += f"\n\nTicket: {ticket or 'none'}" + (f" (`{file}`)" if file else "")
    if done and not pull:  # for the reviewer
        boxes = "\n".join(f"- [ ] Done when: {d}" for d in done)
        body = body.replace("\n\n## Version\n", f"\n{boxes}\n\n## Version\n", 1)
    for k, text in given.items():
        body = section(body, QUESTIONS[k], text)
    for heading, text in generated.items():
        body = section(body, heading, text)
    body = body.strip() + ("" if END in body else f"\n\n{END}") + "\n"

    if a.dry_run or person:
        print(f"\n{title}\n{'-' * len(title)}\n{body}")
    if a.dry_run or (person and not input(f"{'Update' if pull else 'Open'} this pull request into {base}? [y/N] ").lower().startswith("y")):
        return print("nothing sent to GitHub")
    if pull:
        run("gh", "pr", "edit", branch, "--title", title, "--base", base, "--body-file", "-", text=body)
        print(f"updated pull request #{pull['number']}")
    else:
        draft = ["--draft"] if a.draft else []
        print(run("gh", "pr", "create", *draft, "--head", branch, "--base", base, "--title", title, "--body-file", "-", text=body))
    for w in warnings:
        print(f"⚠️ {w} A person has to decide; an agent may not.")
    if not passed:
        print("❌ The tests do not pass: see the report. Repair that before anyone reviews this.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="task pr --")
    p.add_argument("command", choices=["open", "summary", "check"], help=argparse.SUPPRESS)
    p.add_argument("branch", nargs="?", help="for summary and check")
    p.add_argument("--base", help="the branch to merge into; without it: main for a hotfix, otherwise dev if there is one")
    p.add_argument("--title", help="type(APP-n): what changed; without it: the commit with the biggest change")
    for option, heading in QUESTIONS.items():
        p.add_argument(f"--{option}", help=f'the text under "{heading}"')
    p.add_argument("--draft", action="store_true")
    p.add_argument("--dry-run", action="store_true", help="print the description, send nothing")
    args = p.parse_args()
    run("git", "fetch", "-q", "--prune", "origin")
    try:
        {"open": do_open, "summary": do_summary, "check": do_check}[args.command](args)
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nstopped, nothing sent to GitHub")
