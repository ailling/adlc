"""Ask a person for a decision in Linear, wait for the answer, and check it before a deploy.

linear:ask   makes a ticket in the column "Needs you", from the part of walkthrough/decisions.md with that name
linear:wait  waits until a person has answered in a comment on that ticket
linear:gate  GitHub runs it before a deploy to UAT or production: without the approval of that version it stops

Only a comment of the person the ticket is assigned to counts, never the column: moving a card decides nothing. Their newest comment is the answer, so
changing your mind is one more comment. A newest comment without a clear answer is no approval, also after an earlier one. Comments that begin with 🤖 are ours. This key writes under the name of the person, so that sign is the only difference
"""
import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from linear import ask

PAGE = Path("walkthrough/decisions.md")
WAITING, ROBOT = "Needs you", "🤖"
WORDS = {"approved": "approve", "yes": "approve", "ok": "approve", "rejected": "reject", "no": "reject"}
SETTING = re.compile(r"^(Step|Role|Title|Blocks|Answers|Story): (.+)\n", re.MULTILINE)
FIND = """query($key: String!, $mark: String!) { viewer { id }
  teams(first: 1, filter: {key: {eq: $key}}) { nodes { id states(first: 50) { nodes { id name } } } }
  issues(first: 2, filter: {team: {key: {eq: $key}}, description: {contains: $mark}}) { nodes { id identifier url assignee { id }
    comments(first: 100) { nodes { body createdAt url user { id } botActor { id } } } } } }"""


def team_key():
    return os.environ.get("LINEAR_TEAM_KEY") or "APP"


def repo_id():
    """Every copy is a new repo with a number of its own. So an approval of an earlier run never counts for this one."""
    if os.environ.get("GITHUB_REPOSITORY_ID"):
        return os.environ["GITHUB_REPOSITORY_ID"]
    found = subprocess.run(["gh", "api", "repos/{owner}/{repo}", "--jq", ".id"], check=False, capture_output=True, text=True)
    if found.returncode or not found.stdout.strip().isdigit():  # gh prints an error of GitHub as if it was the answer
        sys.exit(f"cannot ask GitHub which repo this is: {found.stderr.strip()}")
    return found.stdout.strip()


def read(name):
    """The part of the page with this name: its settings, its answers, and the text for the ticket."""
    parts = dict(re.findall(r"^## (\S+)\n(.*?)(?=^## |\Z)", PAGE.read_text(encoding="utf-8"), re.MULTILINE | re.DOTALL))
    if name not in parts:
        sys.exit(f"there is no decision {name}. There are: {', '.join(parts)}")
    text = parts[name].split("### In the walkthrough")[0]
    settings = {key.lower(): value for key, value in SETTING.findall(text)}
    return settings, settings["answers"].split(", "), SETTING.sub("", text).strip()


def find(name, repo):
    mark = f"Decision {name}, run {repo}."
    found = ask(FIND, key=team_key(), mark=mark)
    if not found["teams"]["nodes"]:
        sys.exit(f"this key sees no team {team_key()} in Linear")
    return mark, found


def answer(ticket, answers):
    """What the newest comment of the person says: (answer or None, comment or None). The answer is alone on the first line: "approve, but ..." is none, and a quote neither."""
    person = (ticket["assignee"] or {}).get("id")
    said = [c for c in ticket["comments"]["nodes"] if person and (c["user"] or {}).get("id") == person and not c["botActor"] and not c["body"].lstrip().startswith(ROBOT)]
    if not said:
        return None, None
    newest = max(said, key=lambda c: c["createdAt"])
    first = re.fullmatch(r"[*_`]*(\w+?)[*_`]*[.!]?[*_`]*", (newest["body"].strip().splitlines() or [""])[0].strip())
    word = first[1].lower() if first else ""
    word = WORDS.get(word, word)
    return next((a for a in answers if a.lower() == word), None), newest


def say(ticket, text):
    ask("mutation($i: CommentCreateInput!) { commentCreate(input: $i) { success } }", i={"issueId": ticket["id"], "body": f"{ROBOT} {text}"})


def replied(ticket, comment):
    """Did we write something after this comment? Then do not say it twice, also not after a restart."""
    return any(c["createdAt"] > comment["createdAt"] for c in ticket["comments"]["nodes"] if c["body"].lstrip().startswith(ROBOT))


def block(ticket, tickets):
    """The tickets that wait for this one. Linear keeps one relation when it is made twice, so this also repairs a half-made ticket."""
    for blocked in tickets.split(", "):
        ask("mutation($i: IssueRelationCreateInput!) { issueRelationCreate(input: $i) { success } }",
            i={"issueId": ticket["id"], "relatedIssueId": blocked, "type": "blocks"})


def make(name, advice, link):
    settings, answers, body = read(name)
    mark, found = find(name, repo_id())
    if found["issues"]["nodes"]:
        ticket = found["issues"]["nodes"][0]
        block(ticket, settings["blocks"])
        return print(f"asked before: {ticket['identifier']} {ticket['url']}")
    team = found["teams"]["nodes"][0]
    column = next((s["id"] for s in team["states"]["nodes"] if s["name"] == WAITING), None)
    if not column:
        sys.exit(f"the team {team_key()} has no column {WAITING}. First, in the folder adlc: task setup:linear -- {team_key()}")
    for blocked in settings["blocks"].split(", "):  # first look: in a team without the five tickets, this one would take number 1
        ask("query($id: String!) { issue(id: $id) { id } }", id=blocked)
    lines = [f"**You decide, as {settings['role']}.** Step {settings['step']} of the walkthrough waits for you.", body]
    if advice:
        lines.append(f"{ROBOT} Advice: {advice}")
    if link:
        lines.append(f"More: {link}")
    lines.append(f"**To answer:** write a comment with {' or '.join(f'**{a}**' for a in answers)} alone on the first line. A reason may follow on the next line. Moving this card decides nothing.")
    lines.append(mark)
    new = ask("mutation($i: IssueCreateInput!) { issueCreate(input: $i) { issue { id identifier url } } }",
              i={"teamId": team["id"], "stateId": column, "assigneeId": found["viewer"]["id"], "title": f"Decision: {settings['title']}",
                 "description": "\n\n".join(lines), "priority": 1})["issueCreate"]["issue"]
    block(new, settings["blocks"])
    return print(f"asked: {new['identifier']} {new['url']}\nanswers: {', '.join(answers)}")


def wait(name, minutes):
    settings, answers, _ = read(name)
    repo, until, failed = repo_id(), time.time() + minutes * 60, 0
    while True:
        try:
            _, found = find(name, repo)
            failed = 0
        except (SystemExit, OSError, ValueError) as error:  # a wait can take hours: one bad answer of the network is no reason to stop
            failed += 1
            if failed == 10:
                sys.exit(f"Linear does not answer: {error}")
            time.sleep(10)
            continue
        if not found["issues"]["nodes"]:
            sys.exit(f"{name} was not asked yet: task linear:ask -- {name}")
        ticket = found["issues"]["nodes"][0]
        chosen, comment = answer(ticket, answers)
        if chosen:
            break
        if comment and not replied(ticket, comment):
            say(ticket, f"I cannot tell which answer that is. Please write a new comment with only {' or '.join(answers)} on the first line.")
        if time.time() > until:
            return print(f"no answer yet: {ticket['identifier']} {ticket['url']}")
        time.sleep(10)
    print(f"answer: {chosen}\ncomment: {comment['url']}\n{comment['body'].strip()}")
    goes_on = settings["story"] in ("any", chosen)
    if not replied(ticket, comment):
        say(ticket, f"Noted: **{chosen}**. " + ("The walkthrough goes on." if goes_on else
            f"The walkthrough stops here. If you decide otherwise later, write a new comment, and type `/walkthrough all-gated {settings['step']}` in Claude."))
    if not goes_on:
        return print("the story stops here")
    done = next(s["id"] for s in found["teams"]["nodes"][0]["states"]["nodes"] if s["name"] == "Done")
    ask("mutation($id: String!, $i: IssueUpdateInput!) { issueUpdate(id: $id, input: $i) { success } }", id=ticket["id"], i={"stateId": done})
    return print("the story goes on")


def gate(environment, version):
    if environment not in ("uat", "production"):
        return print(f"gate: a deploy to {environment} needs no approval")
    tags = subprocess.run(["git", "tag", "--list", "v*", "--sort=v:refname"], check=True, capture_output=True, text=True).stdout.split()
    released = [t for t in tags if re.fullmatch(r"v\d+\.\d+\.\d+", t)]
    if released[:1] == [f"v{version}"]:  # the way back must be open from the first deploy on
        return print(f"gate: {version} is the version from before the gates, so going back to it needs no approval")
    if not os.environ.get("LINEAR_API_KEY"):
        sys.exit("gate: refused. This repo has no secret LINEAR_API_KEY, so nobody can see whether it was approved")
    # an approval stays, so going back to a release that was approved needs no new one. What may go to production may go to UAT too
    refused = f"Nobody was asked whether {version} may go to {environment}"
    for place in dict.fromkeys([environment, "production"]):
        _, found = find(f"{place}-{version}", repo_id())
        for ticket in found["issues"]["nodes"][:1]:
            chosen, _ = answer(ticket, ["approve", "reject"])
            if chosen == "approve":
                return print(f"gate: {version} may go to {environment}, approved in {ticket['identifier']}: {ticket['url']}")
            refused = f"{ticket['identifier']} says {chosen or 'nothing clear yet'} for {version} to {place}: {ticket['url']}"
    sys.exit(f"gate: refused. {refused}")


def main():
    parser = argparse.ArgumentParser(prog="task linear:...")
    actions = parser.add_subparsers(dest="action", required=True)
    one = actions.add_parser("ask")
    one.add_argument("name")
    one.add_argument("--advice-file", type=Path, help="a file with what the agent advises, in one or two sentences. Not the text itself: a quote in it would break the command")
    one.add_argument("--link", help="where to read more, such as the change request")
    two = actions.add_parser("wait")
    two.add_argument("name")
    two.add_argument("--minutes", type=float, default=480)
    three = actions.add_parser("gate")
    three.add_argument("environment")
    three.add_argument("version")
    options = parser.parse_args()
    if options.action == "gate":
        return gate(options.environment, options.version)
    if not os.environ.get("LINEAR_API_KEY"):
        sys.exit("there is no LINEAR_API_KEY: see walkthrough/linear.md")
    if options.action == "ask":
        return make(options.name, options.advice_file and options.advice_file.read_text(encoding="utf-8").strip(), options.link)
    return wait(options.name, options.minutes)


if __name__ == "__main__":
    main()
