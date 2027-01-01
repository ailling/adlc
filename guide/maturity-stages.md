# The maturity stages

This repo builds the release process one stage at a time. Look here to see what works now and what comes next.

> **Now: stages 0 to 8 work.** They were played from start to end on GitHub, with Linear. Next: a whole run of `/walkthrough all-gated`, to prove the first part of stage 10.

✅ works, sometimes by hand · ➡️ next · ⬜ not started

| | Stage | What it adds | How you use it |
|---|---|---|---|
| ✅ | 0. The app | one text file, a small server and its tests | `task run`, `task test` |
| ✅ | 1. Commit messages | [a fixed form](commit-messages.md), with a ticket | `task lint` |
| ✅ | 2. Versions from commits | the commits decide the [version](versioning.md), and `VERSION` has to agree | `task pr`, `task pr:check` |
| ✅ | 3. Release branches | `release/X.Y.Z` holds still for QA and UAT, while [`dev` moves on](environments.md) | by hand, as in the [walkthrough](../walkthrough/README.md) |
| ✅ | 4. CI | GitHub checks every pull request, and makes the [version tags](pipeline.md#the-checks-and-the-tags) | by itself; `task ci:runner` shows on which computer |
| ✅ | 5. Docker image | [one image](pipeline.md#the-docker-image), built once and named after the version | by itself; `task image:run` to try it |
| ✅ | 6. Environments | integration, QA, UAT and production [each run a version](pipeline.md#the-environments) | `task deploy`, `task env:show` |
| ✅ | 7. Agents per role | engineer, reviewer, QA and release manager | [start one yourself](agents.md), or let `/walkthrough` do it |
| ✅ | 8. Tickets in Linear | a ticket [follows the version](#stages-8-and-9-the-tracker) it is in, up to production | [set up Linear](../walkthrough/linear.md) |
| ⬜ | 9. Tickets in Jira | the same with Jira | |
| ➡️ | **10. Human gates** | no deploy without an approval, and agents that [ask when they cannot decide](#stage-10-human-gates) | first part: `/walkthrough all-gated` |

## Stages 8 and 9, the tracker

A *tracker* is where a team keeps its tickets: what to build, who does it, how far it is. A team picks one. Linear works now; Jira is stage 9.

- **The process is the same with both.** Branches, commits and versions only need the id of a ticket, such as `APP-1`.
- **The tracker shows, and does not decide.** A pull request or a deploy moves the card. Moving a card yourself releases nothing.
- **One exception:** in `/walkthrough all-gated`, a comment on a decision ticket is the approval.

To use it in the walkthrough, [set up Linear](../walkthrough/linear.md).

## Stage 10, human gates

A *gate* is a place where work waits for a person. There are two kinds:

| | Approval | Question |
|---|---|---|
| When | always at the same place, such as before UAT | when the ticket, the guide and the code do not have the answer |
| You give | a yes or no for one exact version | a choice or a fact |
| What waits | the release | only that piece of work |

What is easy to undo, an agent decides itself, and writes down.

**Built, and still to be proven in a whole run:** `/walkthrough all-gated` asks its approvals and questions in Linear, and waits for your comment. GitHub refuses a deploy to UAT or production without an approval. One limit: if Claude writes in Linear with your account, the gate cannot prove that a person answered. [How to play it](../walkthrough/steps-with-claude.md#play-it-with-decisions).

**Not built:** an agent that asks a question of its own. The questions in the walkthrough are fixed. Outside it, what an agent cannot decide is in its report.

**In every other mode** an approval is a comment on the change request, and nothing enforces it.

## Where the branches are

`adlc` itself has only `main`, because it is the template. `dev` and the release branches are in your copy, `adlc-walkthrough`: the walkthrough makes them in steps 0, 6 and 17. GitHub makes no tags or images in a template.

## Not on the list

- **Automated hotfixes.** The walkthrough plays one by hand.
- **Feature flags.**
- **Switching users between two running versions without downtime.** That is work for a platform with a real server, and there is none here.
