# The walkthrough with Claude: two agents, two releases and a hotfix

Claude types your commands, its [agents](../guide/agents.md) do the work of their role, and you follow the story and decide. Rather type everything yourself? Use [the steps by hand](steps-by-hand.md).

It all happens in your own copy, `adlc-walkthrough`; the original `adlc` is not touched. Keep the [slides](../guide/deck/Release-process-story-v8.pdf) open next to this page: most steps name theirs.

## Clear up, or start over

**The first time?** Skip this part. **Played before?** Start here, because a copy can be played once. Stop Claude Code and the runner of the old copy, and run these in the folder `adlc`, the original:

```bash
cd ../adlc
git switch main && git pull
# 1. the old copy goes, on GitHub and here. It shows a list, and deletes nothing until you type adlc-walkthrough
task walkthrough:remove
# 2. only with Linear: the old tickets and the board go. It shows them, and asks you to type APP
task linear:reset -- APP
# 3. only with Linear: the new, empty team gets our board. Expect: GitHub ✅ connected
task setup:linear -- APP
```

`APP` is the identifier of your team in Linear.

| Goes | Stays |
|---|---|
| on GitHub: the repo `adlc-walkthrough` with its pull requests, issues and releases, and its Docker images | `adlc`, the original |
| here: the folder with both worktrees, its runner, and the four environments | the work logs, if you answer `y`: they go to `adlc-work-log`, next to `adlc`, and from there into the next copy |
| in Linear: the team with its board and tickets | the connection with GitHub, your key and your other teams |

**You cannot undo the first one.** You can restore the team in Linear [for 30 days](linear.md#start-over-in-linear). A person does this, never Claude. Without [a second token](../guide/setup.md#a-second-token-to-clear-up-optional) the first command says what to click on GitHub, and waits.

## Before you start

You need the [tools](../guide/setup.md#1-install-the-tools), a [login for `gh`](../guide/setup.md#2-log-in-to-github), Docker and [Claude Code](https://code.claude.com). Check the first two:

```bash
# each prints a version: Python 3.12 or newer, Node.js 22.14 or newer
git --version; gh --version; python3 --version; node --version; task --version
# expect: Logged in to github.com. If not: see below
gh auth status
```

**Not logged in?** This shows the link that [makes the token](../guide/setup.md#2-log-in-to-github), asks for it, and logs in `gh`:

```bash
# no folder adlc yet? First: git clone https://github.com/ailling/adlc.git && cd adlc
# expect: Logged in to github.com
task setup:env
```

It also asks for [a second token](../guide/setup.md#a-second-token-to-clear-up-optional), which is optional: with it, `task walkthrough:remove` deletes the old copy on GitHub for you. Press Enter to skip it.

**With Linear?** That is optional. The first time, [set it up](linear.md) before you make the copy.

### Make the copy

In the folder `adlc`, the original:

```bash
# no folder adlc yet? First: git clone https://github.com/ailling/adlc.git && cd adlc && task setup
task walkthrough:new
```

It makes a private repo `adlc-walkthrough` on GitHub and a folder with the same name next to `adlc`, installs the tools and runs the tests. Expect `2 passed`, and then what to do next. If there is still an old copy, you choose: remove it, or keep it and go on. It leaves Linear alone.

### Choose where the checks run

GitHub starts checks on every pull request. They run on your own computer, which costs no minutes, unless you choose otherwise.

**On your own computer:** start Docker. Then open another terminal in the folder `adlc-walkthrough`, and leave it open for the whole story:

```bash
# expect: Listening for Jobs. It also keeps the computer awake, if it can. Ctrl+C stops it
task runner:walkthrough
```

Check it in the first terminal, also in `adlc-walkthrough`:

```bash
# expect: the checks run on: your computer, and no warning
task ci:runner
```

**On GitHub's computers:** make the copy with `task walkthrough:new -- github`, or switch with `task ci:runner:github`. The environments then only run for a moment, so you cannot open them, and every deploy says `before: nothing`. That is right.

More: [where the checks run](README.md#where-the-checks-run).

### Start Claude

```bash
cd ../adlc-walkthrough
claude
```

Answer yes when it asks whether you trust the folder: the limits of the agents only work in a folder that you trust. Also allow the server `linear` if you use Linear.

**Only with Linear**, type these, one at a time:

```text
/mcp               choose linear, and log in with your browser. Look whether it is the right workspace
/import-tickets    expect: APP-1 to APP-5, all Todo. Did you keep the old tickets? Then: /import-tickets reset
```

## How to play

In Claude Code, in your copy, type one of these:

| Command | What it does |
|---|---|
| `/walkthrough` | starts at step 0, in a new copy, and waits for you after each step |
| `/walkthrough 7` | goes on at step 7 |
| `/walkthrough all` | plays every step, with 15 seconds after each one to read along, and ends with a checklist. `/walkthrough all 7` does that from step 7 |
| `/walkthrough all-gated` | the same, but it stops eleven times for a decision of yours, in Linear. [More](#play-it-with-decisions) |

After each step you get a report: what happened, `backlog.txt` before and after, why the version is what it is, two pictures of all commits, what runs where, and what comes next. Ask anything you like. Then reply `c` to continue or `s` to stop.

**`c` is your approval.** If the next step holds a decision, `c` means yes. The big ones are bold below: steps 6, 8, 9, 10, 11, 15 and 17. With `/walkthrough all` you approve them all in advance.

**You are called "Human"**, with the role of the moment, such as "Human, as QA lead". In a company those are several people; here you are [all of them](steps-by-hand.md#who-does-what).

**Four agents take part.** Each starts without knowing the conversation, and ends with a report:

| Agent | Steps | Does |
|---|---|---|
| 🤖 `engineer` | 1, 2, 3, 4, 7, 12, 13 | the work of Agent 1 and Agent 2, with the commands of the steps by hand |
| 🤖 `reviewer` | 3, 5, 7, 12, 14 | reads each pull request before you merge it, and writes its advice on it |
| 🤖 `qa` | 7, 8, 17 | tests every candidate, and writes its advice on the change request |
| 🤖 `release-manager` | 6, 10, 11, 17 | looks whether anything speaks against the cut, the approval and going live |

They advise, and you decide. **If one advises against going on, Claude stops and asks you**, also with `/walkthrough all`. Then `c` goes on anyway.

Everything of a run, with every command, is in the [work log](README.md#the-work-log). New to version numbers? Read [how they work](steps-by-hand.md#how-version-numbers-work) first. The "Why?" boxes in the steps by hand answer more questions, and the [guide](../guide/README.md#one-page-per-subject) has a page for each bigger one.

### Play it with decisions

`/walkthrough all-gated` asks you for nine approvals and two answers, [listed here](decisions.md), and GitHub refuses a deploy to UAT or production that you did not approve. It needs [Linear](linear.md), with our board. This way of playing is new: it has not been played from start to end yet.

1. Claude makes a ticket "Decision: ..." in the column **Needs you**, assigned to you. It says what you decide, in which role, what each answer means, and what the agent advises.
2. Write a comment on it, with your answer alone on the first line: `approve` or `reject`, or `A` or `B`. "approve, but ..." is not an answer. A reason may follow on the next line.
3. Within some ten seconds Claude sees it, notes it on the ticket, moves it to Done, and goes on.

- **Only your comment counts.** Moving the card decides nothing, and neither does typing the answer to Claude.
- **In step 7 the story needs a `reject`**, because QA found a bug in 1.3.0-rc.1. Claude then tries to deploy it to UAT anyway, to show that GitHub refuses.
- **Another answer than the story needs?** Then it stops there. To go on, write a new comment and type `/walkthrough all-gated <step>`. With the two questions, both answers go on.

---

## Step 0. Monday morning: everything at 1.2.4 (slide 12)

**The story.** It is Monday, and nothing is in flight. Every environment runs version 1.2.4. The whole app is one file, `backlog.txt`, with
four lines: two ideas (a CSV export and an Excel export) and two bugs (null values that show up as 'None', and late records that get lost in
production). The icon in front says where each one stands ([what they mean](../guide/setup.md#5-try-it)). By the end of the week all four are dealt with.

**The idea: one shared repo, and a place for each job.** The human and the two agents each have a folder of their own, so they never
touch each other's files. Work comes together on GitHub, through pull requests. `main` is what production runs. `dev` is where new work comes together first.

- **Claude:** tags the start `v1.2.4`, creates `dev`, and adds a git worktree (a folder with its own branch) for each agent. Then it starts 1.2.4 in integration, UAT and production, and checks their health.
- **You decide:** nothing yet.
- **Look at:** "The setup" in the report. In the picture, `main` and `dev` are the same commit.

> **Running now:** integration 1.2.4 · QA nothing · UAT 1.2.4 · production 1.2.4

---

# Chapter 1: Integration and QA

Two agents start on Monday, each with a sensible ticket. Neither knows that both are about to change the same line. In this chapter they
collide, sort it out, and hand a release candidate to QA, which finds something nobody thought of. By the end you know why work meets on
`dev` first, how a version number follows from the commits, and where to fix a bug that is found just before a release.

## Step 1. Agent 1 starts the CSV export (slide 13)

**The story.** Agent 1 picks up its first ticket: APP-1, the CSV export. In `backlog.txt` it is still only an idea: `💡 CSV export is an idea
(APP-1).` By the end of this step that line says `✅ CSV export works`, but only on Agent 1's own branch. Nobody using the app sees a
difference yet.

**The idea: work on a branch, and ask before it joins the rest.** Agent 1 starts from `dev`, where all new work comes together first, and
asks to merge back into it: branch from where your pull request goes. That question is a *pull request*. This one is a *draft*: "you can look, but I am not finished".

- **🤖 Engineer:** as Agent 1, makes a branch, three commits, the tests, and a draft pull request.
- **GitHub:** from now on runs three checks on every pull request: `test`, `lint` and `version`. After a merge it makes the version tag, publishes a Docker image with that version, and starts it in integration or QA.
- **You decide:** nothing.
- **Look at:** the line about null values in the `backlog.txt` table: Agent 1 reworded it. In the picture, its three commits are in its own lane, and none on `dev`.

## Step 2. Agent 2 starts the null-data fix (slide 14)

**The story.** Agent 2 picks up APP-3: null values, meaning missing data, show up as the word 'None' in reports. It is a small fix to one line
of `backlog.txt`: `🐛 Null values show up as ...`. Agent 2 knows nothing about Agent 1's work, which has just reworded that same line.

**The idea: two changes can each be fine and still not fit together.** Agents, like people, work in parallel. Each branch passes its own tests,
because neither contains the other. The problem only exists once both have to live in one place.

- **🤖 Engineer:** as Agent 2, makes a branch, one commit, the tests, and a draft pull request.
- **You decide:** nothing.
- **Look at:** the two lanes in the picture, both starting from the same commit on `dev`.

## Step 3. The small fix lands first: v1.2.5-dev.1 (slide 15)

**The story.** Both pull requests want to go into `dev`. The human takes Agent 2's bug fix first, because it is small and users are waiting for it.
Agent 1 has done nothing wrong, but its pull request now no longer fits.

**The idea: small and urgent goes first, and the bigger change adapts.** Whoever lands second has to solve the conflict, on their own branch. The
merge is a *squash*: all commits of a pull request become one commit on `dev`. And `dev` gets a version: a `fix` makes a patch, so the next
version will be 1.2.5.

- **🤖 Engineer:** as Agent 2, marks pull request #2 as ready.
- **🤖 Reviewer:** reads it, and advises.
- **Claude:** checks its version, merges it into `dev`, and waits for the tag that GitHub makes.
- **You decide:** as reviewer, that this change may go into `dev` first. Is it really only a repair, so that 1.2.5 is right?
- **Look at:** "Why this version", with the one `fix` that decides it, and the check that says `CONFLICTING`.
- **Expected:** pull request #1 now has conflicts, in `VERSION` and `app/backlog.txt`. Leave the button "Resolve conflicts" alone: Agent 1 solves them in step 4.

> **Running now:** integration 1.2.5-dev.1 · QA nothing · UAT 1.2.4 · production 1.2.4

## Step 4. Agent 1 rebases and resolves the conflict (slide 16)

**The story.** Agent 1 finds that the line about null values has changed under its feet. Agent 2 says the bug is fixed; Agent 1's version says that it
also shows up in exports. Both are right, so the answer is not to pick one, but to write a line that keeps both.

**The idea: solve a conflict on your own branch, and prove the result.** Agent 1 does a *rebase*: git takes its commits off and replays them, one by
one, on top of today's `dev`. They become new commits: 002, 004 and 005 come back as 007, 008 and 009. A new test then checks both changes
together, because nobody has tested that combination yet.

- **🤖 Engineer:** as Agent 1, rebases onto `dev`, solves the conflict, adds a test, and updates the pull request. That takes a force-push on its own branch. If Claude Code refuses it, you run it.
- **You decide:** nothing.
- **Look at:** the null-values line before and after: is anything lost? In `VERSION` the higher number stays. In the picture the old commits are faded.

## Step 5. The feature lands: v1.3.0-dev.1 (slide 17)

**The story.** The CSV export is ready, conflict and all. Agent 2 reads it first, because its own fix is part of the result. Then the human reads it and
lets it into `dev`. From now on `dev` holds both changes.

**The idea: the biggest change decides the version.** Until now the next version was going to be 1.2.5. A `feat` is something new for users, so the
target becomes 1.3.0, and the counter behind the dash starts at 1 again.

- **🤖 Reviewer:** reads pull request #1 in Agent 2's place, and advises.
- **Claude:** checks its version, merges it into `dev`, and waits for the tag.
- **You decide:** as reviewer, that the feature may go into `dev`.
- **Look at:** "Why this version": a `feat` and a `fix`, and the `feat` wins.

> **Running now:** integration 1.3.0-dev.1 · QA nothing · UAT 1.2.4 · production 1.2.4

## Step 6. Cut the release: v1.3.0-rc.1 goes to QA (slide 18)

**The story.** `dev` has a new export and a bug fix that users are waiting for. The human decides that this is worth releasing, and hands exactly this
state to QA, the testers.

**The idea: a release branch holds still while `dev` moves on.** *Cutting* a release means making a branch, `release/1.3.0`, from `dev`. From here on it
accepts only fixes, so that QA does not test a moving target. What QA gets is a *release candidate*, rc for short: "this could be 1.3.0, unless you
find something".

- **🤖 Release manager:** looks at what is on `dev`, and advises whether to release it.
- **Claude:** makes the branch `release/1.3.0`, waits for the tag of the first candidate, and opens the change request (CR), the formal question whether this may go live.
- **You decide:** **as release manager, to cut the release.** Is this state of `dev` worth giving to users? Nothing reaches them yet.
- **Look at:** one commit with two tags, `v1.3.0-dev.1` and `v1.3.0-rc.1`, and one image with two names. The *digest*, the fingerprint of an image, is the same.

> **Running now:** integration 1.3.0-dev.1 · **QA 1.3.0-rc.1** · UAT 1.2.4 · production 1.2.4

## Step 7. QA finds a bug: v1.3.0-rc.2 (slide 19)

**The story.** QA exports a report with the value "Smith, Jane", and the columns shift: the comma inside the name is read as a new column. That is a new
ticket, APP-5. All our tests passed, because nobody had thought of this one. QA rejects the candidate, and Agent 1 fixes it.

**The idea: fix a bug where it was found, then carry the fix back.** The bug is in the release candidate, so the fix goes onto the release branch, and
gives a second candidate. This is not a hotfix, because production does not have the bug. Then the release branch is merged into `dev`, the
*forward-merge*. Without that, the bug comes back in the next release.

- **🤖 QA:** tests rc.1. This app has no real export, so it may miss the comma: in the story, you find it.
- **🤖 Engineer:** as Agent 1, fixes it on the release branch.
- **🤖 Reviewer:** reads the fix, and advises.
- **Claude:** reports the bug, merges the fix, waits for the second candidate, updates the change request, and merges the fix into `dev`.
- **You decide:** as QA lead, that rc.1 is not good enough; then as reviewer, that the fix may go into the candidate.
- **Look at:** the `backlog.txt` tables of `release/1.3.0` and `dev`: the fix is in both. In the picture, pull request #4 goes to the release branch.

> **Running now:** integration 1.3.0-dev.2 · **QA 1.3.0-rc.2** · UAT 1.2.4 · production 1.2.4

---

# Chapter 2: UAT and production

There is a candidate that works, as far as we know. Hardly any code changes in this chapter. Instead, three people in turn have to say yes: QA, the
UAT reviewer, and whoever approves the change request. Here you play all three. By the end you know what each of them answers for, and how to be sure that what
they approved is exactly what users get.

## Step 8. QA clears rc.2 (slide 21)

**The story.** QA exports "Smith, Jane" again, and now the columns line up. It finds nothing else, so it *clears* the candidate. The same candidate now goes
to UAT, the user acceptance test, where someone looks at it with the eyes of a user.

**The idea: move the build, do not make a new one.** This is called *promoting*. A new build would be something nobody has tested, even if the code
were the same. So nothing is merged, built or tagged here: UAT starts the very image that QA tested.

- **🤖 QA:** tests rc.2, and advises to clear it or not.
- **Claude:** compares the two candidates, writes on the change request that rc.2 is cleared, and deploys it to UAT.
- **You decide:** **as QA lead, to clear rc.2.** Does the comma fix do what it should, and did nothing else change?
- **Look at:** http://localhost:8003: UAT now has rc.2, and there are no new commits.

> **Running now:** integration 1.3.0-dev.2 · QA 1.3.0-rc.2 · **UAT 1.3.0-rc.2** · production 1.2.4

## Step 9. UAT signs off (slide 22)

**The story.** An internal reviewer uses the export the way a customer would, and is happy with it. They write that down on the change request.

**The idea: a sign-off names one exact version.** Not "the release", but `v1.3.0-rc.2`. If there were an rc.3 tomorrow, this sign-off would not count for
it. That is what makes it worth something later.

- **Claude:** shows what the candidate can do, and writes the sign-off on the change request.
- **You decide:** **as the UAT reviewer, to sign off.** Is this what users need?
- **Look at:** the sign-off names `v1.3.0-rc.2`, not "the release".

## Step 10. The CR is approved: v1.3.0 (slide 23)

**The story.** QA and UAT both said yes, and it is on record. The human approves the change request, and only now does `main` move. The candidate gets
its real name: 1.3.0, without a dash.

**The idea: ship exactly what was approved.** The release is merged with a *merge commit*, never a squash. A merge commit joins two lines of work and keeps
all their commits. A squash would melt the `fix` and `feat` commits into one, and hide what decides the version. Afterwards you check that not a single
file differs from rc.2.

- **🤖 Release manager:** checks that QA and UAT said yes to exactly this candidate, and advises.
- **Claude:** records your approval, merges the release into `main`, waits for the tag `v1.3.0`, and publishes it.
- **You decide:** **as CR approver, that 1.3.0 goes out.** What is in it, what is the risk, and how do we go back?
- **Look at:** the check that `v1.3.0` has the same files and the same image as `v1.3.0-rc.2`. In the picture, `main` moves for the first time.

## Step 11. Live, and tidy up (slide 24)

**The story.** 1.3.0 goes live. In the deck, users now move to a second server; here the container of production is replaced, on
http://localhost:8004. Users have their CSV export. The human cleans up: the release branch has done its job, and the change request can be closed.

**The idea: after a release, `main` goes back into `dev`.** This is the *back-merge*. It brings no new files this time, but `dev` now knows that 1.3.0 is out,
so its next version is counted from there.

- **🤖 Release manager:** checks once more what goes live, and the way back.
- **Claude:** deploys 1.3.0 to production, merges `main` back into `dev`, deletes the release branch, and closes the change request.
- **You decide:** **as release manager, that 1.3.0 goes live now.** If it is not healthy, 1.2.4 comes back.
- **Look at:** the picture: `main` and `dev` end on different commits, with the same files.

> **Running now:** integration 1.3.0-dev.2 · QA 1.3.0-rc.2 · UAT 1.3.0-rc.2 · **production 1.3.0**

---

# Chapter 3: Hotfix

A quiet start: Agent 1 builds the next feature on `dev`. Then production turns out to lose data. The fix has to go out today, but `dev` now holds something that
nobody has tested for release. In this chapter you get the fix to users without that unfinished work, and make sure the bug does not
come back later.

## Step 12. dev moves on: v1.4.0-dev.1 (slide 27)

**The story.** Agent 1 takes the next idea: APP-2, the Excel export. It goes the usual way, from `dev` back into `dev`. Nothing goes wrong here.

**The idea: `dev` runs ahead of production.** From now on `dev` holds something that production must not get yet: the Excel export has not been to QA or UAT.
That is normal, and it is why the two are separate branches. It matters in the next step.

- **🤖 Engineer:** as Agent 1, builds the Excel export.
- **🤖 Reviewer:** reads it, and advises.
- **Claude:** merges it into `dev`, and waits for the tag.
- **You decide:** as reviewer, that the feature may go into `dev`.
- **Look at:** "What is running where": integration is ahead of production.

> **Running now:** **integration 1.4.0-dev.1** · QA 1.3.0-rc.2 · UAT 1.3.0-rc.2 · production 1.3.0

## Step 13. A production bug (slide 28)

**The story.** Late records are being dropped in production: data that arrives late just disappears. It was on the list from the start, as the last line
of `backlog.txt` (APP-4), and now it has to be fixed today. Agent 2 takes it.

**The idea: a hotfix starts from what production runs.** That is `main`, not `dev`: a fix built on `dev` would bring the untested Excel export along. The rule
from step 1 still holds: branch from where your pull request goes. This one goes into `main`, skipping `dev` this once.

- **🤖 Engineer:** as Agent 2, makes a branch from `main`, the fix, a test, and a pull request into `main`.
- **You decide:** nothing.
- **Look at:** the picture: this branch starts from `main`, unlike all the others.

## Step 14. The hotfix lands on main: v1.3.1 (slide 29)

**The story.** The human reviews the fix, merges it into `main`, and gives it to UAT for a quick check: are late records kept, and did nothing else change?

**The idea: a patch number is a promise.** 1.3.1 tells users: only a fix, nothing new. The log of `main` proves it. It shows one `fix` since 1.3.0, and the `feat`
that is waiting on `dev` is not there.

- **🤖 Reviewer:** reads the fix, and advises.
- **Claude:** merges the fix into `main`, waits for the tag `v1.3.1`, deploys it to UAT, and checks it there.
- **You decide:** as reviewer, that the fix may go into `main`; then as UAT reviewer, that 1.3.1 is right.
- **Look at:** "Why this version": one `fix`, and no `feat`. The Excel export is still an idea in `v1.3.1`.

> **Running now:** integration 1.4.0-dev.1 · QA 1.3.0-rc.2 · **UAT 1.3.1** · production 1.3.0

## Step 15. Fast-track CR, then live (slide 30)

**The story.** The human writes a short change request, approves it, and 1.3.1 goes live. Late records are safe again.

**The idea: faster, but not without a decision.** A hotfix skips the release branch and the long round through QA. It does not skip the question "may this go to
production now, and how do we go back?". A person answers it, and it is on record.

- **Claude:** writes the short change request, records your approval, publishes 1.3.1, deploys it to production, and closes the request.
- **You decide:** **as CR approver, that the hotfix goes out now.** The questions are those of step 10.
- **Look at:** http://localhost:8004 runs 1.3.1, and late records are kept. No new commits.

> **Running now:** integration 1.4.0-dev.1 · QA 1.3.0-rc.2 · UAT 1.3.1 · **production 1.3.1**

## Step 16. Bring the fix back into dev: v1.4.0-dev.2 (slide 31)

**The story.** Users are fine, but `dev` never got the fix: it went straight into `main`. The human merges `main` back into `dev`, and all four lines of
`backlog.txt` finally have a ✅.

**The idea: a fix is only finished when it is everywhere.** Without this back-merge, 1.4.0 would be built from a `dev` that still drops late records, and the bug
would return to production. It is easy to forget, because nothing looks broken.

- **Claude:** merges `main` back into `dev`, keeps the higher number where `VERSION` conflicts, checks it against the commits since 1.3.1, and waits for the tag.
- **You decide:** nothing, unless the number and the commits disagree. Then Claude stops and asks you.
- **Look at:** the last `backlog.txt` table: all four lines have a ✅ on `dev`. Production still lacks the Excel export.

> **Running now:** **integration 1.4.0-dev.2** · QA 1.3.0-rc.2 · UAT 1.3.1 · production 1.3.1

---

# Chapter 4: The next release

Three of the four things that we started with are in production. The Excel export is not: it has been on `dev` since step 12, and the hotfix went past it on purpose. In this chapter it gets its turn. The slides end before this.

## Step 17. The Excel export goes live: v1.4.0

**The story.** Production is quiet again, and users ask for the Excel export. The human cuts the next release from `dev`. This time QA finds nothing, so the first candidate is also the last one.

**The idea: finished is not the same as live.** The Excel export was built, reviewed and merged in step 12, and no user has seen it yet. Its ticket says "On dev", not "Done". Only a release changes that. And because the hotfix came back into
`dev` in step 16, 1.4.0 holds that repair too.

- **🤖 Release manager:** advises on the cut, and later checks that QA and UAT said yes to exactly this candidate.
- **🤖 QA:** tests 1.4.0-rc.1, and advises to clear it or not.
- **Claude:** does steps 6 to 11 again for 1.4.0, from the branch `release/1.4.0` to tidying up.
- **You decide:** **the whole road of steps 6 to 11 at once**: as release manager the cut and going live, as QA lead, as UAT reviewer and as CR approver.
- **Look at:** http://localhost:8004 has four lines with a ✅, and in Linear the last ticket goes to Done. Nothing is built: 1.4.0 is the image that integration has been running since step 16.
- **At the end:** Claude shows a checklist of the whole story, saves it in the [work log](README.md#the-work-log), and pushes that folder to `dev`. Compare it with the [expected results](expected-results.md).

> **Running now:** integration 1.4.0-dev.2 · **QA 1.4.0-rc.1** · **UAT 1.4.0-rc.1** · **production 1.4.0**

---

## What to take away

**Where does a fix go?** (slide 32)

| The bug is in | Branch from | Pull request into | Then |
|---|---|---|---|
| `dev` only | `dev` | `dev` | nothing extra |
| a release candidate | `release/X.Y.Z` | `release/X.Y.Z` | new candidate, forward-merge into `dev` |
| production, and it cannot wait | `main` | `main` | new patch version, back-merge into `dev` (and into `release/X.Y.Z` if one is open) |
| production, while a release is on `main` but not live yet | wait | - | finish going live, or roll back and revert on `main`; then hotfix |

**Who did what?** Agents wrote code, tests and PRs, and resolved the conflict. Versions followed from the
commit messages by a fixed rule. The human made the decisions: merge, cut, clear, sign off, approve.

**Which decisions stay with a person, and why?** See [who does what](../guide/who-does-what.md).

## If something goes wrong

- **Something differs from the script:** Claude stops, shows it, and does not repair it by itself. Ask what happened. Then go on with `/walkthrough <step>`, or [start completely fresh](#clear-up-or-start-over).
- **Claude Code refuses a command of the story**, such as the force-push in step 4: in auto mode a safety check can do that. Claude shows you the command. Run it yourself, with a `!` in front of it.
- **A check, an image or a deploy fails:** the steps by hand list [the usual causes](steps-by-hand.md#if-something-goes-wrong).
