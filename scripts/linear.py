"""Everything that talks to Linear with a key. Three tasks use it:

setup:linear  gives a team its columns, and the rules that move a ticket when a pull request changes. Then it checks the connection with GitHub
linear:move   moves the tickets of a version after a deploy, because Linear does not see those. GitHub runs it, in the job deploy
linear:reset  replaces the team by an empty one, to start over

It is Python and not a task because it compares what is there with what we want, and only changes the difference.
The setup never deletes a column or touches a ticket. Why these columns: walkthrough/linear.md
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

API = "https://api.linear.app/graphql"
# name, Linear's own type, color, when a ticket is here. In the order of the board; Canceled and Duplicate are Linear's own, after these
COLUMNS = [
    ("Backlog", "backlog", "#bec2c8", "somebody has the idea"),
    ("Todo", "unstarted", "#e2e2e2", "clear enough to build"),
    ("Needs you", "unstarted", "#d946ef", "a decision that waits for a person: answer in a comment"),
    ("In Progress", "started", "#f2c94c", "a draft pull request is open"),
    ("In Review", "started", "#0f783c", "the pull request is ready for review"),
    ("On dev", "started", "#26b5ce", "merged into dev, and in no release yet"),
    ("In QA", "started", "#f2994a", "in a release candidate that QA tests"),
    ("In UAT", "started", "#eb5757", "users try the version it is in"),
    ("Done", "completed", "#5e6ad2", "the version it is in is live"),
]
# what happens to a pull request, the branch it goes into (a regular expression; "" is every branch), the column
RULES = [
    ("draft", "", "In Progress"),
    ("start", "", "In Review"),  # opened, or no longer a draft
    ("review", "", "In Review"),
    ("merge", "", None),  # by default Linear says Done here, but a merge is not live yet
    ("merge", "^dev$", "On dev"),
    ("merge", "^release/", "In QA"),
    ("merge", "^main$", "In UAT"),  # a hotfix
]
DEPLOYED = {"qa": "In QA", "uat": "In UAT", "production": "Done"}  # Linear itself does "On dev", when the pull request merges
SAY = {"draft": "draft pull request opened", "start": "pull request ready for review", "review": "review asked for or given", "merge": "pull request merged into "}
INTO = {"": "any other branch", "^dev$": "dev", "^release/": "a release branch", "^main$": "main"}
TEAM = """query($key: String!) { organization { name urlKey } integrations(first: 50) { nodes { service } }
  teams(first: 1, filter: {key: {eq: $key}}) { nodes { id name issueCount
  states(first: 50) { nodes { id name type position } }
  gitAutomationStates(first: 50) { nodes { id event state { name } targetBranch { id branchPattern isRegex } } } } } }"""

CONTENT = """query($id: String!) { team(id: $id) { projects(first: 1) { nodes { name } }
  issues(first: 100, includeArchived: true) { nodes { identifier title state { name } } } } }"""

TICKETS = """query($key: String!, $numbers: [Float!]) { teams(first: 1, filter: {key: {eq: $key}}) { nodes {
  states(first: 50) { nodes { id name } }
  issues(first: 50, filter: {number: {in: $numbers}}) { nodes { id identifier state { name } } } } } }"""


def ask(query, **variables):
    request = urllib.request.Request(API, json.dumps({"query": query, "variables": variables}).encode(),
                                     {"Content-Type": "application/json", "Authorization": os.environ["LINEAR_API_KEY"]})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            answer = json.load(response)
    except urllib.error.HTTPError as error:  # Linear explains a refusal in the body
        try:
            answer = json.load(error)
        except ValueError:
            sys.exit(f"Linear says: {error}")
    except OSError as error:
        sys.exit(f"cannot reach Linear: {error}")
    if answer.get("errors"):
        first = answer["errors"][0]
        sys.exit(f"Linear says: {first.get('extensions', {}).get('userPresentableMessage') or first['message']}")
    return answer["data"]


def differences(team):
    """What has to change, as (what to say, the change, its variables)."""
    states = team["states"]["nodes"]
    ids = {s["name"].lower(): s["id"] for s in states}
    todo = []
    for name, kind, color, why in COLUMNS:
        if name.lower() not in ids:
            ids[name.lower()] = new = str(uuid.uuid4())
            todo.append((f"add the column {name}: {why}", "mutation($i: WorkflowStateCreateInput!) { workflowStateCreate(input: $i) { success } }",
                         {"i": {"id": new, "teamId": team["id"], "name": name, "type": kind, "color": color, "description": why}}))
    # Linear puts a new column last of its type. That is right for Needs you, after Todo; between Todo and Done we have five, so there the order matters
    order = [name for name, kind, *_ in COLUMNS if kind == "started"]
    wanted = [name.lower() for name in order]
    now = [s["name"].lower() for s in sorted(states, key=lambda s: s["position"]) if s["name"].lower() in wanted]
    if now != wanted:
        for place, name in enumerate(order, 1):
            todo.append((f"put the column {name} in place {place} between Todo and Done",
                         "mutation($id: String!, $i: WorkflowStateUpdateInput!) { workflowStateUpdate(id: $id, input: $i) { success } }",
                         {"id": ids[name.lower()], "i": {"position": place * 1000}}))

    rules = {(r["event"], (r["targetBranch"] or {}).get("branchPattern", "")): r for r in team["gitAutomationStates"]["nodes"]}
    patterns = {r["targetBranch"]["branchPattern"]: r["targetBranch"]["id"] for r in rules.values() if r["targetBranch"]}
    for event, branch, column in RULES:
        rule = rules.get((event, branch))
        is_now = rule["state"]["name"] if rule and rule["state"] else None
        if (is_now or "").lower() == (column or "").lower():
            continue
        say = f"{SAY[event]}{INTO[branch] if event == 'merge' else ''}: {column or 'the ticket stays'} (now: {is_now or 'no rule'})"
        if column is None:
            todo.append((say, "mutation($id: String!) { gitAutomationStateDelete(id: $id) { success } }", {"id": rule["id"]}))
        elif rule:
            todo.append((say, "mutation($id: String!, $i: GitAutomationStateUpdateInput!) { gitAutomationStateUpdate(id: $id, input: $i) { success } }",
                         {"id": rule["id"], "i": {"stateId": ids[column.lower()]}}))
        else:
            new = {"teamId": team["id"], "event": event, "stateId": ids[column.lower()]}
            if branch and branch not in patterns:  # the branch and its rule in one go, so that a stop never leaves only one of them
                new["targetBranchId"] = patterns[branch] = str(uuid.uuid4())
                todo.append((say, """mutation($b: GitAutomationTargetBranchCreateInput!, $i: GitAutomationStateCreateInput!) {
                             gitAutomationTargetBranchCreate(input: $b) { success } gitAutomationStateCreate(input: $i) { success } }""",
                             {"b": {"id": patterns[branch], "teamId": team["id"], "branchPattern": branch, "isRegex": True}, "i": new}))
                continue
            if branch:
                new["targetBranchId"] = patterns[branch]
            todo.append((say, "mutation($i: GitAutomationStateCreateInput!) { gitAutomationStateCreate(input: $i) { success } }", {"i": new}))
    return todo


def reset(team, key, dry_run):
    """Replace the team by an empty one. Only that gives a fresh start: Linear never gives a number twice in one team, so the next ticket would be number 6."""
    content = ask(CONTENT, id=team["id"])["team"]
    tickets = sorted(content["issues"]["nodes"], key=lambda t: int(t["identifier"].split("-")[-1]))
    ours = {f.read_text().splitlines()[0].strip() for f in Path("tickets-to-import").glob("*.txt")}
    others = [f"{t['identifier']} {t['title']}" for t in tickets if t["title"].strip() not in ours and not t["title"].startswith("Decision: ")]
    others += [f"the project {p['name']}" for p in content["projects"]["nodes"]]
    if others:
        sys.exit(f"The team {team['name']} ({key}) holds work that is not of the walkthrough, so nothing was deleted:\n  " + "\n  ".join(others))
    print(f"This replaces the team {team['name']} ({key}) by an empty one. Gone are its board, its rules and these tickets:")
    for ticket in tickets:
        print(f"  {ticket['identifier']}  {ticket['state']['name']}: {ticket['title']}")
    if not tickets:
        print("  (none)")
    print("The connection with GitHub, your key and the other teams stay.")
    if dry_run:
        return print("Nothing was deleted")
    if not sys.stdin.isatty():
        sys.exit("Nothing was deleted: only a person can say yes to this, in a terminal")
    if input(f"Type {key} to go on: ") != key:
        sys.exit("Nothing was deleted")
    # first the new one, under another name, because Linear does not delete your only team. If Linear refuses this, nothing has changed
    make = "mutation($i: TeamCreateInput!) { teamCreate(input: $i) { team { id } } }"
    # another name every time: Linear keeps an identifier for the team that ever had it, so a fixed one only works once
    other = key[:3] + uuid.uuid4().hex[:3].upper()
    new = ask(make, i={"key": other, "name": f"{team['name']} (new)"})["teamCreate"]["team"]["id"]
    try:
        ask("mutation($id: String!) { teamDelete(id: $id) { success } }", id=team["id"])
    except SystemExit as why:
        sys.exit(f"{why}\nYour team {key} may still be there: look in Linear, Settings > Teams. If it is, delete the empty team {team['name']} (new), {other}, before you try again")
    try:
        ask("mutation($id: String!, $i: TeamUpdateInput!) { teamUpdate(id: $id, input: $i) { success } }", id=new, i={"key": key, "name": team["name"]})
    except SystemExit as why:
        sys.exit(f"{why}\nThe old team is deleted, and the new one is still called {team['name']} (new), {other}. In Linear, in the settings of that team, "
                 f"give it the name {team['name']} and the identifier {key}. Then: task setup:linear -- {key}")
    print(f"done: {team['name']} ({key}) is empty. A mistake? For 30 days you can restore the old one in Linear: Settings > Teams > Recently deleted")
    return print(f"To set it up again: task setup:linear -- {key}")


def move(key, environment, version):
    """Move the tickets of a version to the column of the environment where it runs now. Only forward: an older version moves nothing back."""
    if environment not in DEPLOYED:
        return print(f"tickets: a deploy to {environment} moves none")
    if not os.environ.get("LINEAR_API_KEY"):
        return print("tickets: this repo has no secret LINEAR_API_KEY, so nothing moves in Linear")
    released = subprocess.run(["git", "tag", "--merged", f"v{version}", "--sort=-v:refname"], check=True, capture_output=True, text=True).stdout.split()
    before = [t for t in released if re.fullmatch(r"v\d+\.\d+\.\d+", t) and t != f"v{version}"]
    if not before:
        return print(f"tickets: there is no release before {version}, so there is nothing to move")
    log = subprocess.run(["git", "log", "--no-merges", "--format=%s", f"{before[0]}..v{version}"], check=True, capture_output=True, text=True).stdout
    numbers = sorted({int(n) for line in log.splitlines() for n in re.findall(rf"\b{key}-(\d+)\b", line.split(":")[0])})
    if not numbers:
        return print(f"tickets: no commit between {before[0][1:]} and {version} names one")
    teams = ask(TICKETS, key=key, numbers=numbers)["teams"]["nodes"]
    if not teams:
        sys.exit(f"tickets: this key sees no team {key}")
    ids = {s["name"].lower(): s["id"] for s in teams[0]["states"]["nodes"]}
    column = DEPLOYED[environment]
    if column.lower() not in ids:
        sys.exit(f"tickets: the team {key} has no column {column}. First: task setup:linear -- {key}")
    order = [name.lower() for name, *_ in COLUMNS]
    there = {t["identifier"]: t for t in teams[0]["issues"]["nodes"]}
    for name in [f"{key}-{n}" for n in numbers]:
        now = there[name]["state"]["name"] if name in there else None
        if now is None:
            print(f"tickets: {name} is not in Linear")
        elif now.lower() not in order or order.index(now.lower()) >= order.index(column.lower()):
            print(f"tickets: {name} stays in {now}")
        else:
            ask("mutation($id: String!, $i: IssueUpdateInput!) { issueUpdate(id: $id, input: $i) { success } }", id=there[name]["id"], i={"stateId": ids[column.lower()]})
            print(f"tickets: {name} from {now} to {column}")
    return None


def main():
    if sys.argv[1:2] == ["move"]:
        return move(os.environ.get("LINEAR_TEAM_KEY") or "APP", *sys.argv[2:4])
    parser = argparse.ArgumentParser(prog="task setup:linear --", description="Set up a Linear team for the walkthrough")
    parser.add_argument("key", nargs="?", default=os.environ.get("LINEAR_TEAM_KEY") or "APP", help="the identifier of the team, such as APP")
    parser.add_argument("name", nargs="?", help="make the team with this name, if it is not there")
    parser.add_argument("--reset", action="store_true", help=argparse.SUPPRESS)  # task linear:reset
    parser.add_argument("--dry-run", action="store_true", help="only show what would change")
    options = parser.parse_args()
    key = options.key
    if not re.fullmatch("[A-Z][A-Z0-9]*", key):
        sys.exit(f"{key} is not an identifier: use capitals, such as APP")
    if not os.environ.get("LINEAR_API_KEY"):
        sys.exit("there is no LINEAR_API_KEY in .env: see walkthrough/linear.md")

    found = ask(TEAM, key=key)
    print(f"Workspace: {found['organization']['name']}")
    if options.reset:
        teams = found["teams"]["nodes"]
        return reset(teams[0], key, options.dry_run) if teams else print(f"there is no team {key} here, so there is nothing to delete")
    if not found["teams"]["nodes"]:
        if not options.name:
            sys.exit(f"There is no team {key} here, or your key may not see it. To make it: task setup:linear -- {key} 'Application Team'")
        if options.dry_run:
            return print(f"  would: make the team {options.name} ({key}), and give it our board")
        ask("mutation($i: TeamCreateInput!) { teamCreate(input: $i) { success } }", i={"key": key, "name": options.name})
        print(f"  done: make the team {options.name} ({key})")
        found = ask(TEAM, key=key)
    team = found["teams"]["nodes"][0]

    print(f"Board of the team {team['name']} ({key}):")
    todo = differences(team)
    for say, change, variables in todo:
        if not options.dry_run:
            ask(change, **variables)
        print(f"  {'would' if options.dry_run else 'done'}: {say}")
    if not todo:
        print("  ✅ nothing to change")
    elif not options.dry_run and differences(ask(TEAM, key=key)["teams"]["nodes"][0]):
        sys.exit("something is still different: run it again, and look at the team in Linear")

    connected = "github" in [i["service"] for i in found["integrations"]["nodes"]]
    print("GitHub:")
    if connected:
        print("  ✅ connected to this workspace. Linear does not tell which repos it may see: https://github.com/settings/installations")
    else:
        print("  ❌ not connected, so no ticket will move. Only you can do that, in the browser, with Enable:")
        print(f"     https://linear.app/{found['organization']['urlKey']}/settings/integrations/github")
    print("Next:")
    if (os.environ.get("LINEAR_TEAM_KEY") or "APP") != key:
        print(f"  - put LINEAR_TEAM_KEY={key} in .env, or a new copy gets other names for its tickets")
    print(f"  - in the copy, in Claude: /import-tickets{' reset, because the team has tickets already' if team['issueCount'] else ''}")
    return None if connected else sys.exit(1)


if __name__ == "__main__":
    main()
