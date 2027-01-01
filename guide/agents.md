# The agents

Four roles in this repo have a Claude agent. This page says what each one does, how to start it, and how far you can trust its limits.

> **An agent advises or builds. A person decides.** Each agent has one role, starts with an empty conversation, and ends with a report.

## The roles

| Role | The agent | The person | Agent in walkthrough steps |
|---|---|---|---|
| **Engineer** | builds one ticket: the change, its test and the pull request | | 1, 2, 3, 4, 7, 12, 13 |
| **Reviewer** | reads a pull request it did not write, and advises | 👤 merges | 3, 5, 7, 12, 14 |
| **QA** | tests a release candidate where it runs, and advises | 👤 clears or rejects it | 7, 8, 17 |
| **Release manager** | lists what would ship, names the risks, drafts the change request and the commands | 👤 cuts, merges and deploys | 6, 10, 11, 17 |
| **UAT reviewer** | none | 👤 signs off: is this what users need? | |
| **CR approver** | none | 👤 approves the change request (CR): may it go live? | |

The last two have no agent because they are only a decision, and someone has to answer for it.

```mermaid
flowchart LR
    engineer["🤖 engineer"] -- "pull request" --> reviewer["🤖 reviewer"]
    reviewer -- "advice" --> merge{"👤 merge?"}
    merge -- "no" --> engineer
    merge -- "yes" --> manager["🤖 release-manager"]
    manager -- "what, risks,<br>commands" --> cut{"👤 cut?"}
    cut -- "1.3.0-rc.1" --> qa["🤖 qa"]
    qa -- "advice" --> clear{"👤 clear?"}
    clear -- "no" --> engineer
    clear -- "yes" --> live["👤 UAT, change<br>request, live"]
    classDef agent fill:#d9f2ec,stroke:#0f8f7a,color:#111
    classDef person fill:#ffe9c7,stroke:#b87a14,color:#111
    class engineer,reviewer,manager,qa agent
    class merge,cut,clear,live person
```

## Use them

**First, once in each new copy:** start `claude` in the folder and answer that you trust it. Without that, the check on their commands [does not run](#what-the-limits-are-worth).

**The three that advise** work well inside a conversation. Type `@agent-` and choose:

```text
@agent-reviewer review pull request 12
@agent-qa test candidate 1.3.0-rc.2, the last release was v1.2.4
@agent-release-manager can we release what is on dev?
```

**The engineer** works best in a session of its own, because you can talk to it while it builds. Give each its own git worktree, a working folder of the same repo. In `adlc-walkthrough/worktree-agent1`:

```bash
claude --agent engineer "Build the ticket APP-1"
```

A second engineer can work at the same time, in another terminal and in `worktree-agent2`.

**In the walkthrough**, `/walkthrough` starts all four for you, and stops if one advises against the next decision: [how to play](../walkthrough/steps-with-claude.md#how-to-play). There the engineer only runs the commands of [the steps by hand](../walkthrough/steps-by-hand.md), because later steps need exactly those lines.

An agent sees its own file, `CLAUDE.md` and your task, and not your conversation. So give it the ticket, the pull request number or the version, but not your opinion. In the report, look for the proof behind each "yes", and for what it could *not* check.

## What each one can do

Only the engineer changes files. The other three can read with `git` and `gh`, run `task env:show` and `task pr:check`, comment on GitHub if you ask for it, and run what the table adds:

| | Commands |
|---|---|
| `engineer` | all, except: merge or approve, push to `main`, `dev` or a release branch, force-push without `--force-with-lease`, make a version tag or a release, deploy, change settings |
| `reviewer` | `task test`, `task lint` |
| `qa` | `task test`, and opening the four environments |
| `release-manager` | `task wait:image` |

A comment of these three begins with 🤖, because GitHub shows it under your name. It is advice, never a sign-off.

No role may touch `.env` files.

## What the limits are worth

There are three limits, and each catches what the one before lets through:

1. **The text** of the agent says what its role is. It nearly always follows that, but nothing forces it.
2. **`tools:`** takes tools away. Without Edit and Write an agent has no tool to change a file, but Bash can do that too.
3. **`role.py`** looks at each Bash command first and refuses what is not in the role. It also works in the mode that asks no permission (`bypassPermissions`).

- **⚠️ `role.py` only works in a folder that you trust.** In any other folder the agent runs *without* this check, and only a short warning about "not been trusted" shows it.
- **It stops mistakes, not an attack.** It reads the text of a command. An engineer could write a script that does something else, and `task test` runs the code of the branch.
- **The real locks are on GitHub:** protected branches, which need [a paid plan or a public repo](setup.md#what-a-free-github-plan-can-do), and a token with few rights. The token from the [setup](setup.md#2-log-in-to-github) cannot delete a repository. It can still merge, start deploys, and delete branches and tags.

## Change one, or add one

Everything Claude Code reads for this repo is in git, so the whole team has the same agents:

```text
.claude/
  agents/               one file per role: engineer.md, reviewer.md, qa.md, release-manager.md
  hooks/role.py         refuses commands that are not in the role
  commands/             what you type with a slash: /commit, /push, /walkthrough, /import-tickets
  settings.json         what Claude may do in this repo, in any role
CLAUDE.md               the rules of the repo: every agent reads them too
```

An agent (Claude Code says *subagent*) is a Markdown file: settings at the top, instructions below.

```yaml
---
name: reviewer                       # what you call it
description: Reads one open pull ... # Claude reads this to choose an agent by itself
tools: Read, Grep, Glob, Bash        # no Edit and no Write
hooks: ...                           # runs role.py before each Bash command
---
```

**To change one,** edit its file; Claude Code sees that within seconds. Keep it short: what it needs, the steps, what it never does, and how its report looks.

**To add one,** copy the `hooks:` block of another agent and put the new name at the end of its command. **Without that block nothing is checked.** Then add the role to `role.py`; until you do, every command of that role is refused. Try it on something you know the answer to, such as a pull request with a mistake in it.

Add a role only if the work needs fresh eyes or different rights. For work with one right answer, make a task: [who does what](who-does-what.md).

## Not built yet

- **Nothing starts an agent by itself.** You do, or `/walkthrough` does.
- **An agent cannot stop to ask you a question of its own.** What it cannot decide is in its report. See [human gates](maturity-stages.md#stage-10-human-gates).

More in the documentation of Claude Code: [subagents](https://code.claude.com/docs/en/sub-agents), [hooks](https://code.claude.com/docs/en/hooks).
