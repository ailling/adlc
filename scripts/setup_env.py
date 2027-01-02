"""Make .env, ask for the GitHub tokens that are not in it yet, and log in gh with the first one: task setup:env.

Safe to run again: it keeps what is there. A token is never shown, and never part of a command: it goes to gh through its environment or a pipe.
It only uses what comes with Python, also an older one, because this runs before task setup.
"""

import getpass
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

NEW = "https://github.com/settings/tokens/new?description="
TOKENS = {
    "GH_TOKEN": {
        "what": "The login of gh, for you and for Claude. It cannot delete a repo.",
        "link": NEW + "ADLC%20Walkthrough&scopes=repo,workflow,read:org,gist,read:packages",
        "scopes": ["repo", "workflow", "read:org", "gist", "read:packages"],
    },
    "GH_DELETE_TOKEN": {
        "what": "Optional: lets task walkthrough:remove delete your copy on GitHub, with its images, after you confirm it. Without it, the task says "
                "what to click.\nThis token can delete EVERY repo of yours, so keep it as safe as a password.",
        "link": NEW + "ADLC%20clear%20up&scopes=delete_repo,delete:packages,read:packages",
        "scopes": ["delete_repo", "delete:packages", "read:packages"],
    },
}
# a bigger scope includes the smaller one
INCLUDES = {"read:packages": {"write:packages"}, "read:org": {"write:org", "admin:org"}}
TRIES = 3


def line_of(name):
    return re.compile(rf"^[ \t]*(?:export[ \t]+)?{name}[ \t]*=(.*)$", re.MULTILINE)


def value(text, name):
    """What .env says for this name, or nothing. The last line counts, as it does for Task."""
    found = line_of(name).findall(text)
    if not found:
        return ""
    raw = found[-1].strip()
    if raw[:1] in ("'", '"'):
        return raw[1:].split(raw[0])[0].strip()
    return re.split(r"(?:^|\s)#", raw)[0].strip()


def with_value(text, name, token):
    """The same text with this token in it. Every other line stays as it is."""
    found = list(line_of(name).finditer(text))
    if found:
        start, end = found[-1].span()
        ending = "\r" if text[start:end].endswith("\r") else ""
        return text[:start] + f"{name}={token}" + ending + text[end:]
    if text and not text.endswith("\n"):
        text += "\n"
    return text + f"{name}={token}\n"


def read(path):
    with open(path, encoding="utf-8", newline="") as file:
        return file.read()


def save(path, text):
    """All or nothing: a new file that only you can read, which then takes the place of the old one."""
    path = Path(os.path.realpath(path))
    handle, new = tempfile.mkstemp(prefix=".env.", dir=path.parent)  # mode 600, and git ignores the name
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as file:
            file.write(text)
        os.replace(new, path)
    except BaseException:
        os.unlink(new)
        raise


def gh(*command, token=None, give=None, show=False):
    """Run gh with this token, or else with its own login."""
    env = {name: text for name, text in os.environ.items() if name not in ("GH_TOKEN", "GITHUB_TOKEN", "GH_DELETE_TOKEN")}
    if token:
        env["GH_TOKEN"] = token
    out = None if show else subprocess.PIPE
    return subprocess.run(["gh", *command], env=env, input=give, stdout=out, stderr=out, text=True, check=False)


def look(token=None):
    """Ask GitHub whose token this is: ("ok", account, scopes), ("refused", "", None) or ("unknown", "", None). No scopes: GitHub does not say."""
    answer = gh("api", "user", "--include", token=token)
    text = answer.stdout.replace("\r", "")
    if answer.returncode:
        refused = "HTTP 401" in answer.stderr or re.match(r"HTTP/\S+ 401", text)
        return ("refused" if refused else "unknown"), "", None
    head, _, body = text.partition("\n\n")
    account = re.search(r'"login":\s*"([^"]+)"', body)
    scopes = re.search(r"^x-oauth-scopes:(.*)$", head, re.IGNORECASE | re.MULTILINE)
    return "ok", account.group(1) if account else "", [s.strip() for s in scopes.group(1).split(",") if s.strip()] if scopes else None


def warnings(name, scopes):
    if scopes is None:
        return ["note: GitHub does not say what this token may do, so its scopes could not be checked"]
    have = set(scopes)
    missing = [s for s in TOKENS[name]["scopes"] if s not in have and not INCLUDES.get(s, set()) & have]
    found = []
    if missing:
        found.append("warning: this token misses " + ", ".join(missing) + ". Add that on https://github.com/settings/tokens: the token stays the same")
    if name == "GH_TOKEN" and "delete_repo" in have:
        found.append("warning: this token can delete your repos, and Claude uses it too. Better take delete_repo away on https://github.com/settings/tokens")
    return found


def ask(name, other):
    """Ask for a token until GitHub knows it: (token, account), or nothing when it is skipped. other: the account it has to belong to."""
    print(f"\n{name}\n{TOKENS[name]['what']}\nMake it here, the scopes are selected already:\n  {TOKENS[name]['link']}")
    for _ in range(TRIES):
        token = getpass.getpass("Paste it (you will not see it), or press Enter to skip: ").strip()
        if not token:
            print("skipped")
            return None
        if not re.fullmatch(r"[A-Za-z0-9_]{20,255}", token):
            print("that is not a GitHub token: it has only letters, digits and _, and starts with ghp_. Nothing was saved")
            continue
        state, account, scopes = look(token)
        if state == "refused":
            print("GitHub refuses this token. Is it complete, and not expired? Nothing was saved")
            continue
        if state == "unknown":
            print("could not reach GitHub to check this token, so nothing was saved. Run this again later")
            return None
        if other and account != other:
            print(f"this token belongs to {account}, and the login to {other}: they have to be the same account. Nothing was saved")
            continue
        for warning in warnings(name, scopes):
            print(warning)
        return token, account
    print(f"stopped after {TRIES} tries. Run this again when you have the right token")
    return None


def log_in(token, account):
    """Give gh the token. It keeps a login that works, unless you say yes."""
    state, now, _ = look()
    if state == "ok":
        if gh("auth", "token", "--hostname", "github.com").stdout.strip() == token:
            print(f"\ngh uses this token already, as {now}")
            return True
        print(f"\ngh is logged in already, as {now}.")
        if input(f"Replace that login with GH_TOKEN, of {account}? [y/N] ").strip().lower() not in ("y", "yes"):
            print("kept: the login of gh")
            return True
    if gh("auth", "login", "--hostname", "github.com", "--with-token", give=token + "\n", show=True).returncode:
        print("gh could not log in with GH_TOKEN. Look at what it says above")
        return False
    # with HTTPS, git push needs this login too. With SSH it uses your key
    if gh("config", "get", "git_protocol", "--host", "github.com").stdout.strip() != "ssh":
        gh("auth", "setup-git", "--hostname", "github.com", show=True)
    return gh("auth", "status", "--hostname", "github.com", show=True).returncode == 0


def main(env=Path(".env"), template=Path(".env.template")):
    if env.exists():
        os.chmod(env, 0o600)
        print(".env is there already: what is in it stays")
    else:
        if not template.exists():
            print("there is no .env.template here. Run this in the folder adlc")
            return 1
        save(env, read(template))
        print("made .env, which only you can read. Git ignores it")
    if not sys.stdin.isatty():
        print("The tokens still have to be entered: a person does that, with task setup:env in a terminal")
        return 0
    try:
        gh("--version")
    except FileNotFoundError:
        print("gh is missing: install it first (guide/setup.md, 'Install the tools'), and run this again")
        return 1

    accounts = {}
    refused = []
    for name in TOKENS:
        token = value(read(env), name)
        if token:
            state, accounts[name], scopes = look(token)
            if state != "refused":
                print(f"{name}: already set" + ("" if state == "ok" else ", but GitHub could not be reached to check it"))
                for warning in warnings(name, scopes) if state == "ok" else []:
                    print(warning)
                continue
            print(f"{name}: already set, but GitHub refuses it. Give a new one, or skip to keep it")
        other = (accounts.get("GH_TOKEN") or look()[1]) if name == "GH_DELETE_TOKEN" else ""
        answer = ask(name, other)
        if answer:
            save(env, with_value(read(env), name, answer[0]))
            accounts[name] = answer[1]
            print(f"saved in .env: {name}, of {answer[1]}")
        elif token:
            refused.append(name)
    if accounts.get("GH_TOKEN") and accounts.get("GH_DELETE_TOKEN") and accounts["GH_TOKEN"] != accounts["GH_DELETE_TOKEN"]:
        print(f"warning: GH_TOKEN is of {accounts['GH_TOKEN']}, and GH_DELETE_TOKEN of {accounts['GH_DELETE_TOKEN']}. They have to be the same account")

    done = True
    if accounts.get("GH_TOKEN"):
        done = log_in(value(read(env), "GH_TOKEN"), accounts["GH_TOKEN"])
    elif look()[0] == "ok":
        print("\ngh keeps the login that it has")
    else:
        print("\ngh is not logged in, or GitHub could not be reached. Run this again with a token, or run: gh auth login")
        done = "GH_TOKEN" not in refused
    for name in ("GH_TOKEN", "GITHUB_TOKEN"):
        if os.environ.get(name):
            print(f"note: your terminal sets {name}, and gh uses that instead of its login. To stop that: unset {name}")
    return 0 if done else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nstopped. What was saved before this stays in .env")
        sys.exit(130)
