# The walkthrough by hand: two agents, two releases and a hotfix

This is the story from the deck in `guide/deck/` (`Release-process-story-v8`), done for real on GitHub, in
your own copy of this repo: `adlc-walkthrough`. The original `adlc` is not touched.
Two agents work at the same time, collide, and get their work to production. The human (you) makes the decisions.

In this guide you type every command yourself. To let Claude type them and only make the decisions, use
[the guide with Claude](steps-with-claude.md). What you need before the first run is in the [README](README.md).

Keep the deck open next to this page: each step names its slide. The deck still has the old names of the tickets:

| In the deck | Here | What |
|---|---|---|
| ENG-101 | APP-1 | CSV export |
| ENG-104 | APP-2 | Excel export |
| ENG-102 | APP-3 | null values |
| ENG-105 | APP-4 | late records |
| ENG-103 | APP-5 | commas in CSV values |

```bash
# open the deck, from the root of the repo
open guide/deck/Release-process-story-v8.pdf
```

`open` is for macOS. On Linux use `xdg-open`, with one file or folder at a time: `xdg-open "$(task work-log)/step-00"` instead of `open "$(task work-log)"/step-00/*`.

Every step has the same shape: the story, the idea behind it, the commands, and what just happened. A "Why?" box answers a question
you may have; skip it if you do not. At the end of each step, a **Picture** block draws all commits so far.

## Who does what

Use three terminals, each in its own folder. `adlc-walkthrough` is the human's, and a clone of the GitHub repo. `worktree-agent1` and `worktree-agent2`, inside it, are *git worktrees* of that
clone: extra folders of the same repo, each with a branch of its own. Agents usually work like this, several on one computer. Every block below says which one it belongs to.

| Terminal | Folder | Does |
|---|---|---|
| **Human** | `adlc-walkthrough` | review, merge, cut the release, approve |
| **Agent 1** | `adlc-walkthrough/worktree-agent1` | the CSV export feature (APP-1), later the comma fix and Excel export |
| **Agent 2** | `adlc-walkthrough/worktree-agent2` | the null-data bug fix (APP-3), later the production hotfix |

You play the human, and type the agents' commands too, so you see every move. To let Claude play an agent instead, run `claude`
in that agent's folder and give it the text of the step. The merging stays with the human.

**The human is like a conductor**: they do not play an instrument, but decide when each part comes in. In a company that is not one person. Here you
play all of these roles, and each step names the one you have at that moment:

| Role | Decides | Steps |
|---|---|---|
| reviewer | is this change good enough to merge? | 3, 5, 7, 12, 14 |
| release manager | what do we release, and when? Also tidies up, and brings changes back to `dev` | 6, 7, 10, 11, 15, 16, 17 |
| QA lead | does the candidate have bugs? | 7, 8, 17 |
| UAT reviewer | is this what users need? | 9, 14, 17 |
| CR approver | may it go live? | 10, 15, 17 |

You also type the merges and releases, because nothing does that yet. Later stages take over that work; the decisions stay.

**What is real and what is played by hand.** The branches, commits, conflict, pull requests and tags are
real. GitHub runs the checks on every pull request, and makes the version tags after a merge, each with a
[Docker image](../guide/pipeline.md#the-docker-image). The four [environments](../guide/pipeline.md#the-environments) are containers on your own computer. The deck's feature flags and
its switch between two production servers are left out.

**Numbers.** The deck calls commits 001, 002, ... and pull requests #201 to #205. Yours will have real
hashes and other pull request numbers, so the commands use branch names.

**One difference from the deck, on purpose.** The deck lets features branch off `main` (for example slides 7, 9, 11, 13 and 14). Here they
start from `dev`. The rule is then simply: branch from where your pull request goes.

---

## Clear up, or start over

**The first time?** Skip this part. **Played before?** Then start here: a copy can be played once. Stop Claude Code and the runner of the old copy, and run these in the folder `adlc`, the original:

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

| Goes | Stays |
|---|---|
| on GitHub: the repo `adlc-walkthrough` with its pull requests, issues and releases, and its Docker images | `adlc`, the original |
| here: the folder with both worktrees, its runner, and the four environments | the work logs, if you answer `y`: they go to `adlc-work-log`, next to `adlc`, and from there into the next copy |
| in Linear: the team with its board and tickets | the connection with GitHub, your key and your other teams |

**You cannot undo the first one.** The team in Linear can be restored [for 30 days](linear.md#start-over-in-linear). A person does this, never Claude. Without [a second token](../guide/setup.md#a-second-token-to-clear-up-optional) the first
command says what to click on GitHub, and waits.

## Preamble. Make your own copy from the template

`adlc` is a *template*: GitHub copies its files into a new private repo of your own, `adlc-walkthrough`, without the history. Nothing you do there can reach
the original.

**First: the tools and the login.** The first command below only works with the GitHub CLI, `gh`, installed and logged in. You also need git, Python, Node.js and
Task. [Set up](../guide/setup.md#1-install-the-tools) has the commands for macOS and Linux, and [how to log in](../guide/setup.md#2-log-in-to-github).
Check:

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

### Make the copy

One command, in the folder `adlc`, the original:

```bash
# no folder adlc yet? First: git clone https://github.com/ailling/adlc.git && cd adlc && task setup
task walkthrough:new
```

- It makes a private repo `adlc-walkthrough` on GitHub, and a folder with the same name next to `adlc`. It installs the tools and runs the tests. Expect `2 passed`.
- **Is there still an old copy?** Then you choose: type its name to remove it, as `task walkthrough:remove` does, or press Enter to keep it and go on. So you can also run this again when it stopped halfway. It leaves Linear alone: see [clear up, or start over](#clear-up-or-start-over).
- **The checks run on your own computer** after this. Rather on GitHub's? `task walkthrough:new -- github`. See the next part.
- **It ends with what you do next.**

The copy is the only GitHub repo you need, and the whole story happens in it. Step 0 adds what is missing: the tag `v1.2.4`, the branch `dev`, and a git worktree for each agent.

### Choose where the checks run

GitHub runs checks on every pull request: on GitHub's computers, or on your own, which costs no minutes. `task walkthrough:new` chooses your own. You can switch at any time.

**On GitHub's computers:** there is nothing to do. But the environments then only run for a moment, to check them: you cannot open them. Every deploy then says `before: nothing`, and that is right: each job gets a new computer.

**On your own computer:** start Docker, because the images and the environments need it. Then open **another terminal**, in the folder `adlc-walkthrough`, and leave it open for the whole story:

```bash
# expect: Listening for Jobs. It also keeps the computer awake, if it can. Ctrl+C stops it
task runner:walkthrough
```

Back in the first terminal, also in `adlc-walkthrough`:

```bash
# expect: the checks run on: your computer, and no warning
task ci:runner
```

To switch: `task ci:runner:github`, or `task setup:runner` and then `task ci:runner:local`. More about it: [where the checks run](README.md#where-the-checks-run).

### Connect Linear (optional)

With this you see the five tickets of the story in [Linear](https://linear.app), and they follow the story. **It also works without Linear:** then skip this part.

**The first time**, do [set up Linear](linear.md) before you make the copy. After that this is in place: GitHub is connected in Linear, and `.env` in the folder `adlc` holds `LINEAR_API_KEY`, and `LINEAR_TEAM_KEY` if you chose another identifier than ours.

**Every later time**, the team is empty again after [clearing up](#clear-up-or-start-over).

**Then, for every run**, with the team "Application Team" and its identifier `APP` as the example:

1. Claude Code, in the copy. Answer yes twice: you trust the folder, and you allow the server `linear`:

   ```bash
   cd ../adlc-walkthrough
   claude
   ```

2. In Claude, one at a time:

   ```text
   /mcp               choose linear, and log in with your browser. Look whether it is the right workspace
   /import-tickets    expect: APP-1 to APP-5, all Todo. Did you keep the old tickets? Then: /import-tickets reset
   ```

Then leave Claude with `/exit`. Without Claude you can make the tickets [by hand](linear.md#5-in-every-new-copy).

---

## Step 0. Monday morning: everything at 1.2.4 (slide 12)

**The story.** It is Monday, and nothing is in flight. Every environment runs version 1.2.4. The whole app is one file, `backlog.txt`, with
four lines: two ideas (a CSV export and an Excel export) and two bugs (null values that show up as 'None', and late records that get lost in
production). The icon in front says where each one stands ([what they mean](../guide/setup.md#5-try-it)). By the end of the week all four are dealt with.

**The idea: one shared repo, and a place for each job.** The human and the two agents each have a folder of their own, so they never
touch each other's files. Work comes together on GitHub, through pull requests. `main` is what production runs. `dev` is where new work comes together first.

**Human**: in your copy, `adlc-walkthrough`, set up the terminal. The task prints some settings and `eval` runs them in your
terminal, which a task cannot do by itself: comments are allowed in pasted commands, short output prints
directly (long output still opens in a viewer that ends with `(END)` or `:`; `q` closes it), and from step 0 on the commands you type here are written to the [work log](README.md#the-work-log).

```bash
eval "$(task setup:terminal)"
```

**Human**: get the repo ready for the story. Stay in this folder until the end.

```bash
task setup:walkthrough
```

The task does this. It is safe to run again: it only makes what is missing, and stops if the story has already begun.

1. Checks that this is your copy, that nobody has changed it yet, and that no images of an older copy are in the way.
2. Tags the first commit `v1.2.4`, because a template does not bring tags, and pushes the tag.
3. Makes the branch `dev` at the same commit, and pushes it.
4. Installs the tools and runs the tests. Expect 2 passed, one commit tagged `v1.2.4`, and the four starting lines.
5. Makes the folder for the [work log](README.md#the-work-log) of this run, such as `work-log/2026-12-29-001`.

**Agent 1**: open the second terminal in `adlc-walkthrough`, then add a worktree (the task runs `git worktree add` and `task setup`) and go there:

```bash
eval "$(task setup:terminal)"
task setup:agent1
cd worktree-agent1
```

**Agent 2**: open the third terminal in `adlc-walkthrough`, then the same:

```bash
eval "$(task setup:terminal)"
task setup:agent2
cd worktree-agent2
# expect: three folders. The agents are on no branch yet ("detached HEAD"): each makes one when it picks up a ticket
git worktree list
```

**Human**: the push of `dev` made GitHub publish the first [Docker image](../guide/pipeline.md#the-docker-image), of version 1.2.4. Wait for it: if publishing does not work, you want to know now.

```bash
# expect: ghcr.io/<you>/adlc-walkthrough:1.2.4, its digest (sha256:...) and "built now"
task wait:image -- v1.2.4
# then GitHub starts it as integration. Expect: deployed: integration 1.2.4 http://localhost:8001 (health: ok, ...)
task wait:deploy -- v1.2.4
```

**Human**: the other two that run at the start are UAT and production. GitHub never starts a deploy to those by itself, so you ask for it. QA stays empty until step 6.

```bash
# expect, for each: deployed: ... (health: ok, version: 1.2.4, page: the backlog of v1.2.4, ...)
task deploy -- uat 1.2.4
task deploy -- production 1.2.4
```

With the jobs on your own computer you can open them now: integration is http://localhost:8001, QA 8002, UAT 8003 and production 8004. `task env:show` lists them at any time, and http://localhost:8001/version says which version it is.

> **Why? What the health check asks**
>
> Three things: does `/health` say `ok`, does `/version` say the version you asked for, and is the page the `backlog.txt` of that version? Every version says `ok`, and `/version` repeats what the deploy told it, so only the page proves that the right files run. If one
> fails, the version from before comes back, and the task ends with an error.

> **Why? A worktree, not another clone**
>
> A clone is a full copy with a history of its own. A **worktree** is one more folder on the history you already have: quick to make, and nothing is downloaded.
>
> | | Each folder has its own | All folders share |
> |---|---|---|
> | Worktrees | files, current branch, unfinished changes | commits, branches, tags, and what `git fetch` brought in |
>
> - **A branch can be open in one folder at a time.** Git refuses the second one, so two agents cannot work on the same branch by accident.
> - **Sharing the history is not sharing the work.** Agent 2's fix does not show up in Agent 1's files until Agent 1 takes it in, in step 4.
> - The prefix `worktree-` is the one Claude Code uses when you start it with `claude --worktree agent1`.

> **Why? Branches are not environments** (slide 8)
>
> A **branch** holds code. An **environment** is a place where one build runs. Builds move between environments; branches do not
> map onto them one to one.
>
> | Environment | Runs | Comes from |
> |---|---|---|
> | Integration | the latest `dev` build, for example `1.3.0-dev.1` | `dev` |
> | QA (testers look for bugs) | a release candidate, `1.3.0-rc.1` | `release/1.3.0` |
> | UAT (user acceptance test: is this what users need?) | the same candidate, once QA clears it | `release/1.3.0` |
> | Production | that same build, now named `1.3.0` | `main` |
>
> **Integration** is a real environment in the design, not a step in a pipeline: a running copy where everyone's merged work
> comes together for the first time. Here every environment is one container.
>
> **UAT is not fed by `main`** in a normal release. It tests the candidate *before* the merge, so `main` only receives what was signed
> off. A hotfix, an urgent fix for production, is the exception: it lands on `main`, is checked in UAT, and then goes live.
>
> **QA has a branch, but a temporary one**: `release/1.3.0`, from step 6 to step 11. It holds still while `dev` moves on. A permanent
> `qa` or `staging` branch tends to drift: fixes stay behind in it, and every merge from branch to branch makes a new commit to build,
> so you can ship something nobody tested. UAT does the job of staging, and needs no branch of its own.

**What just happened.** There are three folders, one local history and one GitHub repo. `main` and `dev` point at the same commit, 001, which is tagged `v1.2.4`.

> **Running now:** integration 1.2.4 · QA nothing · UAT 1.2.4 · production 1.2.4

**Next:** before the work starts, how a change gets its version number.

**Picture**, in the Human terminal. It draws the repos as they are now, so do it before the next step.

```bash
task diagram -- 0
open "$(task work-log)"/step-00/*
```

## How version numbers work

A version is `MAJOR.MINOR.PATCH`. The number tells users what to expect from an update:

| Part | Goes up when | Commit | From 1.2.4 |
|---|---|---|---|
| PATCH | a bug is fixed, or something is faster | `fix`, `perf` | 1.2.5 |
| MINOR | there is something new, and what existed still works | `feat` | 1.3.0 |
| MAJOR | something that worked before stops working or works differently | any type with `!`, and `BREAKING CHANGE:` | 2.0.0 |

Other types, such as `docs`, `test` and `chore`, do not change the version.

**How the next version is chosen:**

1. Take the last released version.
2. List the commits since then.
3. The biggest change wins, once. Ten fixes and one feature are one MINOR step, not eleven steps.
4. The parts to the right go back to 0: 1.2.4 becomes 1.3.0, not 1.3.4.

**The part after the dash** says it is not released yet. `1.3.0-dev.1` is the first build of `dev` on the way to 1.3.0, and
`1.3.0-rc.2` the second candidate. That counter starts at 1 again when the target version changes.

Nothing in this story breaks what existed, so MAJOR never moves. `feat(APP-7)!: rename the csv columns` would make it 2.0.0.

**The file `VERSION`** holds the version that a branch is building: one number, never with a dash. On `dev` it goes to 1.2.5 when the null fix lands, and to
1.3.0 when the CSV export lands. The pull request that changes the number also changes the file, so the reviewer sees both. The tags below are
made from it. Who does what, and what checks it, is in [versioning](../guide/versioning.md).

**The proof.** At every tag, you list the commits that decide the version, always with the same command. `--no-merges` leaves out the
merge commits: they are all `chore` and do not count.

**Who makes the tag?** GitHub does, after every push to `dev`, `main` or a release branch. It first runs the tests and the linters again. Then *semantic-release* reads the same
log, works out the number, and compares it with `VERSION`. If they agree, it makes the tag; if not, it stops. If nothing new asks for a version, as with the merge back in step 11, there is no tag. You wait for it with `task wait:tag`, and look at the log to see
that you agree. After the tag GitHub publishes the Docker image with the same version, and `task wait:image` shows it. On `dev` and on a release branch it then deploys that version, and `task wait:deploy` shows the health check. The steps are in [`.github/workflows/ci.yml`](../.github/workflows/ci.yml).

```text
git log --oneline --no-merges <last release>..<branch>
```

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

**Agent 1**: make a branch and three small commits: groundwork, the feature, its test.

```bash
# the ticket: what to build, and when it is done
cat tickets-to-import/1-feat-csv-export.txt
# branch off dev
git fetch origin
git switch --no-track -c feat/APP-1-csv-export origin/dev

# commit 002, groundwork: this touches the null-values line
perl -pi -e "s/^🐛 Null values.*/🐛 Null values show up as 'None' in reports and exports (APP-3)./" app/backlog.txt
git commit -am "refactor(APP-1): reshape data formatting for export"

# commit 004, the feature. It is something new, so this branch now builds 1.3.0
perl -pi -e "s/^💡 CSV export is an idea.*/✅ CSV export works (APP-1)./" app/backlog.txt
echo 1.3.0 > VERSION
git commit -am "feat(APP-1): export data to csv"

# commit 005, a test for the feature
cat > app/test_csv_export.py <<'PY'
from server import BACKLOG


def test_csv_export_works():
    assert "✅ CSV export works" in BACKLOG.read_text(encoding="utf-8")
PY
git add app/test_csv_export.py
git commit -m "test(APP-1): cover the csv export"
```

**Agent 1**: check that it works, put the branch on GitHub, and open the draft pull request into `dev`. `task pr` fills in the
[template](../.github/pull_request_template.md): it finds the title and the commits by itself, takes the reason and "done when" from the ticket, recommends a version, and warns if `VERSION` says something else. It also runs the tests once more, and puts a
[report](../guide/versioning.md#the-test-report) in: how many passed, of which kind, which are new, and the coverage. Leave out an
option, such as `--what`, and it asks you. For every new pull request it asks two things: `Title`, where Enter accepts the title it suggests, and
`Open this pull request into dev?`, after it has shown the text: answer `y`.

```bash
# expect: 3 passed
task test
git push -u origin HEAD
task pr -- --draft --base dev \
  --what "Reports can be exported to CSV. The line about null values now names exports too." \
  --checked "The new test checks that the CSV export works." \
  --risk "Low: in the app, only its own line and the one about null values change. Undo: revert this commit."
```

**What just happened.** The export exists on one branch, in three small commits. `dev` and `main` did not change. The pull request lists those commits, counts them per type, and says that
`VERSION` goes to 1.3.0. The first commit also reworded
the line about null values. It looks harmless. Remember it.

> **What GitHub does now.** Opening the pull request starts three checks: `test`, `lint`, and `version`, which also looks at the title. They run the same tasks as you do, on a
> clean machine, so "it works on my computer" is no longer enough. You see them at the bottom of the pull request, and with `gh pr checks feat/APP-1-csv-export`.

**Next:** at the same time, Agent 2 starts on a bug.

**Picture**, in the Human terminal:

```bash
task diagram -- 1
open "$(task work-log)"/step-01/*
```

## Step 2. Agent 2 starts the null-data fix (slide 14)

**The story.** Agent 2 picks up APP-3: null values, meaning missing data, show up as the word 'None' in reports. It is a small fix to one line
of `backlog.txt`: `🐛 Null values show up as ...`. Agent 2 knows nothing about Agent 1's work, which has just reworded that same line.

**The idea: two changes can each be fine and still not fit together.** Agents, like people, work in parallel. Each branch passes its own tests,
because neither contains the other. The problem only exists once both have to live in one place.

**Agent 2**: branch, fix, test, and open a draft pull request, just like Agent 1.

```bash
# the ticket
cat tickets-to-import/3-bug-null-values.txt
# branch off dev
git fetch origin
git switch --no-track -c fix/APP-3-null-data origin/dev

# commit 003, the fix and its test: a line only gets a ✅ if a test covers it
perl -pi -e "s/^🐛 Null values.*/✅ Null values show as n\/a in reports (APP-3 fixed)./" app/backlog.txt
cat > app/test_null_data.py <<'PY'
from server import BACKLOG


def test_null_values_show_as_na():
    assert "✅ Null values show as n/a in reports" in BACKLOG.read_text(encoding="utf-8")
PY
# a repair, so this branch builds 1.2.5
echo 1.2.5 > VERSION
git add app/test_null_data.py
git commit -am "fix(APP-3): handle null data"

# expect: 3 passed
task test
git push -u origin HEAD
task pr -- --draft --base dev \
  --what "Null values show as n/a in reports." \
  --checked "The new test checks that null values show as n/a." \
  --risk "Low: one line. Undo: revert this commit."
```

**Human**: see both pull requests next to each other.

```bash
gh pr list
```

**What just happened.** There are two open pull requests into `dev`, and both look healthy. Nothing warns you yet: a conflict only shows up when
one of them lands. The two also disagree about `VERSION`: 1.3.0 and 1.2.5. Each is right for its own branch.

**Next:** one of the two has to go first.

**Picture**, in the Human terminal:

```bash
task diagram -- 2
open "$(task work-log)"/step-02/*
```

## Step 3. The small fix lands first: v1.2.5-dev.1 (slide 15)

**The story.** Both pull requests want to go into `dev`. The human takes Agent 2's bug fix first, because it is small and users are waiting for it.
Agent 1 has done nothing wrong, but its pull request now no longer fits.

**The idea: small and urgent goes first, and the bigger change adapts.** Whoever lands second has to solve the conflict, on their own branch. The
merge is a *squash*: all commits of a pull request become one commit on `dev`. And `dev` gets a version: a `fix` makes a patch, so the next
version will be 1.2.5.

**Agent 2**: say it is ready for review.

```bash
gh pr ready fix/APP-3-null-data
```

**Human**, as reviewer: read the change before you let it in. First the version: `task pr:check` works it out again from what is on GitHub, so you do not have to take the
author's word for it. If the two numbers differ it warns, and then a person decides, never an agent: either the file is wrong, or a commit has the wrong type. What it cannot see is whether the type is honest: is this a repair, and nothing new? That is your job. The template has a part "Review" with
the things to look at; on the website you can tick them.

```bash
# what GitHub found. Expect: pass, three times. "tag", "image" and "deploy" are skipped: they come after the merge
task wait:checks -- fix/APP-3-null-data
# expect: one fix, and 1.2.5 twice: recommended, and in VERSION
task pr:check -- fix/APP-3-null-data
gh pr diff fix/APP-3-null-data
```

**Human**, as reviewer: happy with it? Squash-merge it into `dev` (commit 006), and delete the branch on GitHub.
Do not use `gh pr merge --delete-branch` here: it also cleans up on your computer, and removes the whole folder of the agent that has this branch open.

```bash
gh pr merge fix/APP-3-null-data --squash
git push origin --delete fix/APP-3-null-data
```

**Human**: the merge gives `dev` a version. GitHub makes the tag; you check that you agree. The log shows one `fix` since v1.2.4, so PATCH goes up: 1.2.5. The `-dev.1` marks
the first integration build on the way there.

```bash
# GitHub tests dev, and then semantic-release makes the tag
task wait:tag -- v1.2.5-dev.1
# and then the Docker image of that version. Expect: its name, its digest (sha256:...) and "built now"
task wait:image -- v1.2.5-dev.1
# and then integration runs it. Expect: health: ok, and before: 1.2.4
task wait:deploy -- v1.2.5-dev.1
# the commits that decide the version
git log --oneline --no-merges v1.2.4..origin/dev
```

**Human**: see what this did to Agent 1's pull request.

```bash
# expect: CONFLICTING (if it says UNKNOWN, GitHub is still working it out: run it again)
gh pr view feat/APP-1-csv-export --json mergeable --jq .mergeable
```

This is meant to happen. Both agents changed the null-values line in `app/backlog.txt`, and both changed `VERSION`. The page of pull request #1 now has a button
"Resolve conflicts": leave it, because Agent 1 solves them on its own branch in step 4. GitHub runs no checks on it until then: it cannot combine the two branches.

> **Why? What `(#2)` means**
>
> The log now has a line like `fix(APP-3): handle null data (#2)`. **`(#2)` is the number of the pull request**, not of the agent. GitHub adds it
> when it squash-merges, so that you can go from a line in the log to the discussion behind it. GitHub counts in the order things are *opened*, not
> merged: that is why #2 is in the log before #1. Issues use the same counter, so our change requests (the approvals for
> production, from step 6) take numbers too.
>
> | In a line of the log | Means | Given by |
> |---|---|---|
> | `APP-3` | the ticket: why we do this | the team |
> | `(#2)` | the pull request: how it was reviewed and merged | GitHub |
> | `f503696` | the commit itself | git |
>
> In a clean run the numbers are:
>
> | Number | What | Opened by | Step |
> |---|---|---|---|
> | #1 | pull request, CSV export (APP-1) | Agent 1 | 1 |
> | #2 | pull request, null-data fix (APP-3) | Agent 2 | 2 |
> | #3 | issue, the change request for 1.3.0 | Human | 6 |
> | #4 | pull request, CSV commas (APP-5) | Agent 1 | 7 |
> | #5 | pull request, release 1.3.0 | Human | 10 |
> | #6 | pull request, Excel export (APP-2) | Agent 1 | 12 |
> | #7 | pull request, late records (APP-4) | Agent 2 | 13 |
> | #8 | issue, the change request for 1.3.1 | Human | 15 |

> **Why? How does Agent 1 find out?**
>
> Git does not notify anyone: you learn about new commits on GitHub when you run `git fetch`. With worktrees one fetch is enough for all folders, but no
> files change, so Agent 1 still has to look. Here the human checks the pull request
> and sees `CONFLICTING`. The habit to learn: **fetch and compare with `dev` when you start, and before you say "ready for review"**.

**What just happened.** `dev` has the fix and a version, 1.2.5-dev.1. Production still runs 1.2.4, bug included: null values are annoying
but not urgent, so this fix travels with the next release. A bug that cannot wait gets a hotfix, in step 13. Agent 1's branch did not change at
all, and yet its pull request went from fine to conflicting.

> **Later:** a workflow could comment on every pull request that conflicts after `dev` moves.

> **Running now:** integration 1.2.5-dev.1 · QA nothing · UAT 1.2.4 · production 1.2.4

**Next:** Agent 1 has to make its work fit.

**Picture**, in the Human terminal:

```bash
task diagram -- 3
open "$(task work-log)"/step-03/*
```

## Step 4. Agent 1 rebases and resolves the conflict (slide 16)

**The story.** Agent 1 finds that the line about null values has changed under its feet. Agent 2 says the bug is fixed; Agent 1's version says that it
also shows up in exports. Both are right, so the answer is not to pick one, but to write a line that keeps both.

**The idea: solve a conflict on your own branch, and prove the result.** Agent 1 does a *rebase*: git takes its commits off and replays them, one by
one, on top of today's `dev`. They become new commits: 002, 004 and 005 come back as 007, 008 and 009. A new test then checks both changes
together, because nobody has tested that combination yet.

**Agent 1**: start the rebase. It stops with `CONFLICT` at the first commit. That is expected.

```bash
git fetch origin
git rebase origin/dev
```

**Agent 1**: look at the conflict. Between `<<<<<<<` and `=======` is what `dev` has (Agent 2's fix); below it,
up to `>>>>>>>`, is Agent 1's line.

```bash
cat app/backlog.txt
```

**Agent 1**: write the combined line, then continue. It stops again, at the commit with the feature: `CONFLICT` in `VERSION`. That is expected too.

```bash
# drop the three marker lines and the line from Agent 1, then widen the fixed line
perl -ni -e 'print unless /^(<<<<<<< |=======$|>>>>>>> |🐛 Null values)/' app/backlog.txt
perl -pi -e "s/^✅ Null values show as.*/✅ Null values show as n\/a in reports and exports (APP-3 fixed)./" app/backlog.txt
# check: no markers left, one line about null values
cat app/backlog.txt
# continue the rebase, keeping the commit message as it is
git add app/backlog.txt
GIT_EDITOR=true git rebase --continue
```

**Agent 1**: `dev` says 1.2.5, this branch says 1.3.0. The rule: **keep the higher number.** 1.3.0 contains the fix too.

```bash
cat VERSION
echo 1.3.0 > VERSION
git add VERSION
GIT_EDITOR=true git rebase --continue
```

**Agent 1**: add a test that proves the two changes work together (commit 010), then update the pull request.

```bash
cat > app/test_csv_null_data.py <<'PY'
from server import BACKLOG


def test_csv_export_handles_null_data():
    text = BACKLOG.read_text(encoding="utf-8")
    assert "✅ CSV export works" in text
    assert "✅ Null values show as n/a in reports and exports" in text
PY
git add app/test_csv_null_data.py
git commit -m "test(APP-1): csv export handles null data"

# expect: 5 passed
task test

# the rebase rewrote this branch, so a normal push is refused. with-lease overwrites the branch on GitHub only if it is
# still as it was at your last fetch; it does not protect a push that you fetched but did not look at
git push --force-with-lease
# the commits are new, so bring the description up to date, and tell the reviewer about the conflict
task pr -- --what "Reports can be exported to CSV. The null fix (APP-3) now covers exports too." \
  --checked "A new test checks the export and the null fix together. I resolved a conflict with the null fix (APP-3): please check the null-values line in app/backlog.txt. In VERSION I kept the higher number."
gh pr ready feat/APP-1-csv-export
```

> **Why? Why take in `dev` at all, and why now?**
>
> **It is good practice.** GitHub does not merge a pull request that conflicts, so Agent 1 has to combine the two changes at some
> point. Now is the cheapest moment: the conflict is one line, and Agent 2 still knows why it changed it. Weeks later it is bigger,
> and the author may have moved on.
>
> **Is Agent 1 trusting Agent 2?** Not directly. It trusts `dev`, and the fix is only there because a human read it and merged it in step 3.
> So the standards belong at the entrance to `dev`: checks by GitHub, and one person reading. Taking in
> Agent 2's *unmerged* branch would be real blind trust, and we never do that.
>
> **If the author is gone**, three things are left to work from: the pull request text, the ticket, and the tests. That is why each
> change has all three.
>
> **Why rebase, and not merge?** Both give exactly the same files, and because we squash, `dev` looks the same afterwards too. Rebase fits
> here: nobody else uses this branch, nobody has reviewed it yet, and the pull request then reads as "my change, on top of today's
> `dev`". Choose **merge** when others work on the branch, when a review is under way (a rebase makes old comments hard to follow), or
> when many commits touch the same lines (a rebase can stop at each one). A merge also needs no force-push.

**What just happened.** Agent 1's branch now contains Agent 2's fix, plus its own work on top, plus a test for the two together. The description says what was
resolved, so it does not hide in the diff. `dev` did not
change: the whole conflict was solved in Agent 1's own corner.

**Next:** the pull request fits again, so it can be reviewed.

**Picture**, in the Human terminal:

```bash
task diagram -- 4
open "$(task work-log)"/step-04/*
```

## Step 5. The feature lands: v1.3.0-dev.1 (slide 17)

**The story.** The CSV export is ready, conflict and all. Agent 2 reads it first, because its own fix is part of the result. Then the human reads it and
lets it into `dev`. From now on `dev` holds both changes.

**The idea: the biggest change decides the version.** Until now the next version was going to be 1.2.5. A `feat` is something new for users, so the
target becomes 1.3.0, and the counter behind the dash starts at 1 again.

**Agent 2**: review Agent 1's work. (GitHub does not let an account approve its own pull request, and all three
terminals use your account, so the review is a comment.)

```bash
# what GitHub found, on the branch combined with dev. Expect: pass, three times
task wait:checks -- feat/APP-1-csv-export
# expect: one feat, and 1.3.0 twice: recommended, and in VERSION
task pr:check -- feat/APP-1-csv-export
gh pr diff feat/APP-1-csv-export
gh pr comment feat/APP-1-csv-export --body "Reviewed: VERSION 1.3.0 is right, the null fix is kept, and a test covers both together."
```

**Human**, as reviewer: read it too, above all the combined line about null values.

```bash
gh pr diff feat/APP-1-csv-export
```

**Human**, as reviewer: approve by merging (commit 011).

```bash
gh pr merge feat/APP-1-csv-export --squash
git push origin --delete feat/APP-1-csv-export
```

**Human**: wait for the tag, and check it. The log now shows a `feat` and a `fix` since v1.2.4. The `feat` wins, so MINOR goes up and PATCH goes back to 0.

```bash
task wait:tag -- v1.3.0-dev.1
task wait:image -- v1.3.0-dev.1
task wait:deploy -- v1.3.0-dev.1
# the commits that decide the version
git log --oneline --no-merges v1.2.4..origin/dev
```

> **Why? The solution is new code**
>
> Nobody had seen the combined line before Agent 1 wrote it. Even a conflict-free update can break something, so two things check it:
> the test for both changes together, and a review of the result.

**What just happened.** Agent 1's four commits became one on `dev`. There will never be a released 1.2.5: that fix now travels inside 1.3.0.

> **Running now:** integration 1.3.0-dev.1 · QA nothing · UAT 1.2.4 · production 1.2.4

> **More:** what if users need the null fix now, but not the export? [Shipping only a fix](../guide/shipping-only-a-fix.md).

**Next:** is this worth giving to users?

**Picture**, in the Human terminal:

```bash
task diagram -- 5
open "$(task work-log)"/step-05/*
```

## Step 6. Cut the release: v1.3.0-rc.1 goes to QA (slide 18)

**The story.** `dev` has a new export and a bug fix that users are waiting for. The human decides that this is worth releasing, and hands exactly this
state to QA, the testers.

**The idea: a release branch holds still while `dev` moves on.** *Cutting* a release means making a branch, `release/1.3.0`, from `dev`. From here on it
accepts only fixes, so that QA does not test a moving target. What QA gets is a *release candidate*, rc for short: "this could be 1.3.0, unless you
find something".

**Human decision, as release manager:** this state of `dev` is worth releasing.

**Human**, as release manager: cut the branch. GitHub names the first candidate.

```bash
# cut the release branch from dev
git switch --no-track -c release/1.3.0 origin/dev
git push -u origin release/1.3.0
# the commits that decide the version: the same two, so the same target
git log --oneline --no-merges v1.2.4..origin/release/1.3.0
# GitHub tags the first release candidate
task wait:tag -- v1.3.0-rc.1
# expect: "nothing was built", and the digest of 1.3.0-dev.1: one commit, one image, two names
task wait:image -- v1.3.0-rc.1
# QA runs it. Expect: deployed: qa 1.3.0-rc.1 http://localhost:8002
task wait:deploy -- v1.3.0-rc.1
# both tags are on the same commit: the build moves on, it is not rebuilt
git log -1 --oneline --decorate
```

**Human**, as release manager: open the *change request* (CR) now: the document that asks for permission to change production. We also use it as the logbook of this
release. The deck writes it at step 10; starting it here gives the QA and UAT decisions a place to live.

```bash
CR=$(gh issue create --title "CR: release 1.3.0 to production" --body "Contents: CSV export (APP-1), null-data fix (APP-3). Risk: low. Rollback: go back to v1.2.4.")
echo "$CR"
```

If you close this terminal along the way, `CR` is gone. Set it again with:

```bash
CR=$(gh issue list --search "CR: release 1.3.0 in:title" --json url --jq '.[0].url')
echo "$CR"
```

**What just happened.** No file changed, not even `VERSION`: `dev` was already building 1.3.0. One commit now has two names: `v1.3.0-dev.1` and `v1.3.0-rc.1`. What was tested on `dev` is what QA gets.
And a cut is not a release: users notice nothing, and you can still delete the branch.

> **Running now:** integration 1.3.0-dev.1 · **QA 1.3.0-rc.1** · UAT 1.2.4 · production 1.2.4

**Next:** QA tries things the agents did not.

**Picture**, in the Human terminal:

```bash
task diagram -- 6
open "$(task work-log)"/step-06/*
```

## Step 7. QA finds a bug: v1.3.0-rc.2 (slide 19)

**The story.** QA exports a report with the value "Smith, Jane", and the columns shift: the comma inside the name is read as a new column. That is a new
ticket, APP-5. All our tests passed, because nobody had thought of this one. QA rejects the candidate, and Agent 1 fixes it.

**The idea: fix a bug where it was found, then carry the fix back.** The bug is in the release candidate, so the fix goes onto the release branch, and
gives a second candidate. This is not a hotfix, because production does not have the bug. Then the release branch is merged into `dev`, the
*forward-merge*. Without that, the bug comes back in the next release.

**Human**, as QA lead: look at the candidate, here or on http://localhost:8002, and report a bug.

```bash
git show v1.3.0-rc.1:app/backlog.txt
gh issue comment "$CR" --body "QA on v1.3.0-rc.1: commas inside values break the CSV columns (APP-5). Not cleared."
```

**Agent 1**: branch from `release/1.3.0`, fix (commit 012), open a pull request back into it.

```bash
# the ticket that QA wrote; in this story its file is there from the start
cat tickets-to-import/5-bug-csv-commas.txt
git fetch origin
git switch --no-track -c fix/APP-5-csv-commas origin/release/1.3.0
perl -pi -e "s/^✅ CSV export works.*/✅ CSV export works, and values with commas are quoted (APP-1, APP-5 fixed)./" app/backlog.txt
cat > app/test_csv_commas.py <<'PY'
from server import BACKLOG


def test_csv_export_quotes_commas():
    assert "values with commas are quoted" in BACKLOG.read_text(encoding="utf-8")
PY
git add app/test_csv_commas.py
# VERSION stays 1.3.0: that is not released yet, so the fix becomes part of it
git commit -am "fix(APP-5): quote csv values that contain commas"
# expect: 6 passed
task test
git push -u origin HEAD
task pr -- --base release/1.3.0 \
  --what "Values with commas are quoted in the CSV export." \
  --checked "The new test checks that values with commas are quoted." \
  --risk "Low: only values with commas change. Undo: revert this commit."
```

**Human**, as reviewer: review it.

```bash
# expect: pass, three times
task wait:checks -- fix/APP-5-csv-commas
# expect: one fix, and still 1.3.0: the feat before it decides
task pr:check -- fix/APP-5-csv-commas
gh pr diff fix/APP-5-csv-commas
```

**Human**, as reviewer: merge it into the release branch (013), which gives the second candidate. The log shows one more `fix`, but the `feat` still decides: the target
stays 1.3.0, and only the counter moves.

```bash
gh pr merge fix/APP-5-csv-commas --squash
git push origin --delete fix/APP-5-csv-commas
task wait:tag -- v1.3.0-rc.2
task wait:image -- v1.3.0-rc.2
task wait:deploy -- v1.3.0-rc.2
# the commits that decide the version
git log --oneline --no-merges v1.2.4..origin/release/1.3.0
```

**Human**, as release manager: the candidate now holds more than the change request says, so bring that up to date. Whoever approves it in step 10 has to see everything that ships.

```bash
gh issue edit "$CR" --body "Contents: CSV export (APP-1), null-data fix (APP-3), commas in CSV values (APP-5). Risk: low. Rollback: go back to v1.2.4."
```

**Human**, as release manager: bring the fix into `dev` as well (014, the forward-merge). That gives `dev` its second build.

```bash
git switch dev
git pull --ff-only
git merge --no-ff origin/release/1.3.0 -m "chore: forward-merge release/1.3.0 into dev"
git push
# the commits that decide the version: the same three
git log --oneline --no-merges v1.2.4..dev
task wait:tag -- v1.3.0-dev.2
# expect: the digest of rc.2, because the files are the same
task wait:image -- v1.3.0-dev.2
task wait:deploy -- v1.3.0-dev.2
# expect: no output, so dev has the same files as the candidate
git diff v1.3.0-rc.2 v1.3.0-dev.2
```

> **Why? A fix, and yet no 1.3.1**
>
> 1.3.0 is not released yet, so the fix becomes part of it. Compare this with step 14, where the same kind of fix does give a new patch version.

> **Why? What is in rc.2, and what is in dev.2?**
>
> **Both have the comma fix.** Agent 1 fixed it on the release branch, which gave `1.3.0-rc.2`. The human then merged that branch into `dev`,
> which gave `1.3.0-dev.2`.
>
> | Version | Null fix (APP-3) | CSV export (APP-1) | Comma fix (APP-5) | Where |
> |---|---|---|---|---|
> | 1.3.0-dev.1 | yes | yes | no | integration, until step 7 |
> | 1.3.0-rc.1 | yes | yes | no: QA rejects it | QA, until step 7 |
> | **1.3.0-rc.2** | yes | yes | **yes** | QA, and from step 8 UAT |
> | **1.3.0-dev.2** | yes | yes | **yes** | integration |
>
> Right now their files are exactly the same. The difference is what happens next: **rc.2 stands still**, because it is being tested for release, while
> **`dev` moves on** with work for 1.4.0. The number after `rc` or `dev` only counts builds of that branch: that both say 2 is a coincidence.

**What just happened.** QA has a new candidate, and the fix is in both places. Users never saw this bug. That is what QA is for.

> **Running now:** integration 1.3.0-dev.2 · **QA 1.3.0-rc.2** · UAT 1.2.4 · production 1.2.4

**Next:** QA looks again.

**Picture**, in the Human terminal:

```bash
task diagram -- 7
open "$(task work-log)"/step-07/*
```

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

**Human decision, as QA lead:** rc.2 is good enough for UAT.

**Human**, as QA lead: see what changed since the candidate you rejected, and clear this one.

```bash
git diff v1.3.0-rc.1 v1.3.0-rc.2
gh issue comment "$CR" --body "QA: v1.3.0-rc.2 cleared. It goes to UAT."
# expect: deployed: uat 1.3.0-rc.2 http://localhost:8003 (health: ok, ..., before: 1.2.4)
task deploy -- uat 1.3.0-rc.2
```

**What just happened.** UAT gets rc.2. `dev` has the same fix, but nobody tests `dev` for this release. rc.1 never reached UAT.

> **Running now:** integration 1.3.0-dev.2 · QA 1.3.0-rc.2 · **UAT 1.3.0-rc.2** · production 1.2.4

**Next:** QA asked whether it works. UAT asks whether it is what users need.

**Picture**, in the Human terminal:

```bash
task diagram -- 8
open "$(task work-log)"/step-08/*
```

## Step 9. UAT signs off (slide 22)

**The story.** An internal reviewer uses the export the way a customer would, and is happy with it. They write that down on the change request.

**The idea: a sign-off names one exact version.** Not "the release", but `v1.3.0-rc.2`. If there were an rc.3 tomorrow, this sign-off would not count for
it. That is what makes it worth something later.

**Human decision, as UAT reviewer:** this is what users need.

**Human**, as UAT reviewer: read what the candidate can do, here or on http://localhost:8003, and sign it off.

```bash
git show v1.3.0-rc.2:app/backlog.txt
gh issue comment "$CR" --body "UAT: v1.3.0-rc.2 signed off."
```

**What just happened.** Nothing changed in git. The change request now says who accepted what, and `main` still holds 1.2.4.

> **More:** why does this come before the pull request into `main`? And what if two releases wait for UAT? [Branches and environments](../guide/environments.md).

**Next:** it is good. Now someone has to decide that it goes out.

**Picture**, in the Human terminal:

```bash
task diagram -- 9
open "$(task work-log)"/step-09/*
```

## Step 10. The CR is approved: v1.3.0 (slide 23)

**The story.** QA and UAT both said yes, and it is on record. The human approves the change request, and only now does `main` move. The candidate gets
its real name: 1.3.0, without a dash.

**The idea: ship exactly what was approved.** The release is merged with a *merge commit*, never a squash. A merge commit joins two lines of work and keeps
all their commits. A squash would melt the `fix` and `feat` commits into one, and hide what decides the version. Afterwards you check that not a single
file differs from rc.2.

**Human decision, as CR approver:** 1.3.0 goes out.

**Human**, as CR approver: approve, and open the pull request from the release into `main`. Its description lists every commit in the release and counts them per type.

```bash
# approve the change request
gh issue comment "$CR" --body "CR approved. Shipping v1.3.0-rc.2 as v1.3.0."
SUMMARY=$(task pr:summary -- release/1.3.0 --base main)
echo "$SUMMARY"
gh pr create --base main --head release/1.3.0 --title "chore(release): 1.3.0" --body "Ships v1.3.0-rc.2. $CR

$SUMMARY"
```

**Human**, as release manager: check the version once more, before `main` moves. If this warns, do not go on.

```bash
# expect: no fail. Checks can be there twice: for this pull request (version: pass, tag, image and deploy: skipping) and for the push of rc.2 (the other way round)
task wait:checks -- release/1.3.0
# expect: one feat and two fixes, and 1.3.0 twice
task pr:check -- release/1.3.0
```

**Human**, as release manager: merge the release into `main` (015).

```bash
# note --merge, not --squash. --subject replaces the default GitHub message, which is not a conventional commit
gh pr merge release/1.3.0 --merge --subject "chore(release): 1.3.0"
```

**Human**, as release manager: wait for the real version, check that it is exactly what UAT signed off, and publish it.

```bash
task wait:tag -- v1.3.0
# expect: "nothing was built", and the digest of rc.2: production gets the very image that UAT signed off
task wait:image -- v1.3.0
# the commits that decide the version: one feat and two fixes since 1.2.4
git log --oneline --no-merges v1.2.4..origin/main
# expect: no output, so main has the same files as rc.2
git diff v1.3.0-rc.2 v1.3.0
# publish it with a list of changes
gh release create v1.3.0 --verify-tag --title "v1.3.0" --generate-notes
```

**What just happened.** `main` went from 1.2.4 to 1.3.0 in one move. The target that `dev` announced in step 5 is reached, so the dash is gone. The files are
the ones QA and UAT looked at, so 1.3.0 is not built again: the image of rc.2 gets a second name.

**Next:** go live, and tidy up.

**Picture**, in the Human terminal:

```bash
task diagram -- 10
open "$(task work-log)"/step-10/*
```

## Step 11. Live, and tidy up (slide 24)

**The story.** 1.3.0 goes live. In the deck, users now move to a second server; here the container of production is replaced, on
http://localhost:8004. Users have their CSV export. The human cleans up: the release branch has done its job, and the change request can be closed.

**The idea: after a release, `main` goes back into `dev`.** This is the *back-merge*. It brings no new files this time, but `dev` now knows that 1.3.0 is out,
so its next version is counted from there.

**Human**, as release manager: put 1.3.0 in production. If it is not healthy, 1.2.4 comes back by itself, and you stop here.

```bash
# expect: deployed: production 1.3.0 http://localhost:8004 (health: ok, ..., before: 1.2.4)
task deploy -- production 1.3.0
```

**Human**, as release manager: bring `main` back into `dev` (016), remove the finished release branch, close the change request.

```bash
git switch dev
git pull --ff-only
git merge --no-ff origin/main -m "chore: back-merge main into dev after 1.3.0"
git push
# the release branch has done its job; the tags keep its history
git push origin --delete release/1.3.0
git branch -D release/1.3.0
gh issue close "$CR" --comment "v1.3.0 is live."
```

**Human**: look at the whole story so far, and compare it with slide 24. Do this now: from step 12 on, `dev` has new work.

```bash
git log --graph --oneline --decorate origin/main origin/dev
# expect: no output, so main and dev have the same files
git diff origin/main origin/dev
# expect: the two merges that only dev has, 014 and 016
git log --oneline origin/main..origin/dev
```

> **Why? Why is `main` at 015 and `dev` at 016?**
>
> **The files are the same; the commits are not.** 015 and 016 have exactly the same content. They are two merges, made on two branches:
>
> | Commit | On | Joins |
> |---|---|---|
> | 014 | `dev` | 011 (`dev`) and 013 (the comma fix) |
> | 015 | `main` | 001 (`main`) and 013: the release, `v1.3.0` |
> | 016 | `dev` | 014 (`dev`) and 015 (`main`) |
>
> **At the start** both names pointed at one commit, because `dev` had just been created from `main`. No work had been done on either.
>
> **Why can `dev` not simply move to 015?** That is a *fast-forward*: git only moves the name to a newer commit. It works only if `dev` has no commits of its
> own. But `dev` has 014, which is not on `main`. So git has to join the two lines, and that join is a new commit: 016.
>
> **Then why bother, if the files are the same?** Because `dev` now knows about `v1.3.0`. The next version is counted from there.
>
> **Two commands that look alike:** `git pull --ff-only` brings your local `dev` up to date with GitHub, and refuses if that needs a merge. `git merge --no-ff`
> is the back-merge, and always makes a merge commit, so that it is visible in the log.

**What just happened.** Production runs 1.3.0. UAT still says 1.3.0-rc.2: that is the same image, so there is no need to deploy it again. The release branch is gone, but its history lives on in the tags. Of the four lines we started with, one idea and
one bug are done.

> **Running now:** integration 1.3.0-dev.2 · QA 1.3.0-rc.2 · UAT 1.3.0-rc.2 · **production 1.3.0**

**Next:** the work goes on, and production does not wait for a good moment to break.

**Picture**, in the Human terminal:

```bash
task diagram -- 11
open "$(task work-log)"/step-11/*
```

---

# Chapter 3: Hotfix

A quiet start: Agent 1 builds the next feature on `dev`. Then production turns out to lose data. The fix has to go out today, but `dev` now holds something that
nobody has tested for release. In this chapter you get the fix to users without that unfinished work, and make sure the bug does not
come back later.

## Step 12. dev moves on: v1.4.0-dev.1 (slide 27)

**The story.** Agent 1 takes the next idea: APP-2, the Excel export. It goes the usual way, from `dev` back into `dev`. Nothing goes wrong here.

**The idea: `dev` runs ahead of production.** From now on `dev` holds something that production must not get yet: the Excel export has not been to QA or UAT.
That is normal, and it is why the two are separate branches. It matters in the next step.

**Agent 1**: build the feature and open a pull request.

```bash
cat tickets-to-import/2-feat-excel-export.txt
git fetch origin
git switch --no-track -c feat/APP-2-excel-export origin/dev
perl -pi -e "s/^💡 Excel export is an idea.*/✅ Excel export works (APP-2)./" app/backlog.txt
cat > app/test_excel_export.py <<'PY'
from server import BACKLOG


def test_excel_export_works():
    assert "✅ Excel export works" in BACKLOG.read_text(encoding="utf-8")
PY
# something new since 1.3.0, so dev now builds 1.4.0
echo 1.4.0 > VERSION
git add app/test_excel_export.py
git commit -am "feat(APP-2): export data to excel"
# expect: 7 passed
task test
git push -u origin HEAD
task pr -- --base dev \
  --what "Reports can be exported to Excel." \
  --checked "The new test checks that the Excel export works." \
  --risk "Low: nothing that existed changes. Undo: revert this commit."
```

**Human**, as reviewer: check the version and read the change.

```bash
# expect: pass, three times
task wait:checks -- feat/APP-2-excel-export
# expect: one feat, and 1.4.0 twice
task pr:check -- feat/APP-2-excel-export
gh pr diff feat/APP-2-excel-export
```

**Human**, as reviewer: merge it (018), and check the tag. Count from the new release now: one `feat` since v1.3.0, so MINOR goes up to 1.4.0.

```bash
gh pr merge feat/APP-2-excel-export --squash
git push origin --delete feat/APP-2-excel-export
task wait:tag -- v1.4.0-dev.1
task wait:image -- v1.4.0-dev.1
task wait:deploy -- v1.4.0-dev.1
# the commits that decide the version
git log --oneline --no-merges v1.3.0..origin/dev
```

**What just happened.** `dev` is on its way to 1.4.0, while production stays at 1.3.0. For the first time since the release, their files differ.

> **Running now:** **integration 1.4.0-dev.1** · QA 1.3.0-rc.2 · UAT 1.3.0-rc.2 · production 1.3.0

**Next:** a message from production.

**Picture**, in the Human terminal:

```bash
task diagram -- 12
open "$(task work-log)"/step-12/*
```

## Step 13. A production bug (slide 28)

**The story.** Late records are being dropped in production: data that arrives late just disappears. It was on the list from the start, as the last line
of `backlog.txt` (APP-4), and now it has to be fixed today. Agent 2 takes it.

**The idea: a hotfix starts from what production runs.** That is `main`, not `dev`: a fix built on `dev` would bring the untested Excel export along. The rule
from step 1 still holds: branch from where your pull request goes. This one goes into `main`, skipping `dev` this once.

**Agent 2**: fix it, add a test so that it cannot come back unnoticed (commit 019), and open a pull request into `main`.

```bash
cat tickets-to-import/4-bug-late-records.txt
git fetch origin
git switch --no-track -c hotfix/APP-4-late-records origin/main
perl -pi -e "s/^🔥 Late records.*/✅ Late records are kept on ingest (APP-4 fixed)./" app/backlog.txt
cat > app/test_late_records.py <<'PY'
from server import BACKLOG


def test_late_records_are_kept():
    assert "✅ Late records are kept on ingest" in BACKLOG.read_text(encoding="utf-8")
PY
# a repair of 1.3.0, so this branch builds 1.3.1
echo 1.3.1 > VERSION
git add app/test_late_records.py
git commit -am "fix(APP-4): keep late records on ingest"
# expect: 7 passed
task test
git push -u origin HEAD
task pr -- --base main \
  --what "Late records are kept on ingest." \
  --checked "The new test checks that late records are kept." \
  --risk "Low: one line, and nothing new comes along. Undo: go back to v1.3.0."
```

**What just happened.** There is a fix, on a branch that holds production plus one change and nothing else. Production is still broken.

**Next:** the fix goes straight to `main`.

**Picture**, in the Human terminal:

```bash
task diagram -- 13
open "$(task work-log)"/step-13/*
```

## Step 14. The hotfix lands on main: v1.3.1 (slide 29)

**The story.** The human reviews the fix, merges it into `main`, and gives it to UAT for a quick check: are late records kept, and did nothing else change?

**The idea: a patch number is a promise.** 1.3.1 tells users: only a fix, nothing new. The log of `main` proves it. It shows one `fix` since 1.3.0, and the `feat`
that is waiting on `dev` is not there.

**Human**, as reviewer: review it.

```bash
# expect: pass, three times
task wait:checks -- hotfix/APP-4-late-records
# expect: one fix and no feat, and 1.3.1 twice
task pr:check -- hotfix/APP-4-late-records
gh pr diff hotfix/APP-4-late-records
```

**Human**, as reviewer: merge (020), and check the tag. One `fix` since v1.3.0, so PATCH goes up: 1.3.1.

```bash
gh pr merge hotfix/APP-4-late-records --squash
git push origin --delete hotfix/APP-4-late-records
task wait:tag -- v1.3.1
task wait:image -- v1.3.1
# the commits that decide the version
git log --oneline --no-merges v1.3.0..origin/main
```

**Human**, as UAT reviewer: put it in UAT, and do the quick check. Late records are fixed, and Excel export is still only an idea.

```bash
# expect: deployed: uat 1.3.1 http://localhost:8003 (health: ok, ..., before: 1.3.0-rc.2)
task deploy -- uat 1.3.1
git show v1.3.1:app/backlog.txt
```

> **Why? This fix does make a new patch version**
>
> In step 7 a fix did not lead to 1.3.1, because 1.3.0 was not out yet. Now it is. A released version never changes, so the fix needs a number of its own.

**What just happened.** `main` is one fix ahead of production, and UAT has it. The Excel export did not slip along.

> **Running now:** integration 1.4.0-dev.1 · QA 1.3.0-rc.2 · **UAT 1.3.1** · production 1.3.0

**Next:** it is urgent, and still somebody has to say yes.

**Picture**, in the Human terminal:

```bash
task diagram -- 14
open "$(task work-log)"/step-14/*
```

## Step 15. Fast-track CR, then live (slide 30)

**The story.** The human writes a short change request, approves it, and 1.3.1 goes live. Late records are safe again.

**The idea: faster, but not without a decision.** A hotfix skips the release branch and the long round through QA. It does not skip the question "may this go to
production now, and how do we go back?". A person answers it, and it is on record.

**Human decision, as CR approver:** 1.3.1 goes out now.

**Human**, as CR approver: creating the change request is the question; the comment is your approval, and only then does it go live.

```bash
HOTFIX_CR=$(gh issue create --title "CR: hotfix 1.3.1 to production" --body "Fixes late records dropped on ingest (APP-4). UAT check done on v1.3.1. Risk: low. Rollback: go back to v1.3.0.")
gh issue comment "$HOTFIX_CR" --body "Fast-track CR approved."
gh release create v1.3.1 --verify-tag --title "v1.3.1" --generate-notes
# expect: deployed: production 1.3.1 http://localhost:8004 (health: ok, ..., before: 1.3.0). An error? Then 1.3.0 is back: leave the change request open
task deploy -- production 1.3.1
```

**Human**, as release manager: it is healthy, so close the change request.

```bash
gh issue close "$HOTFIX_CR" --comment "v1.3.1 is live."
```

**What just happened.** Production runs 1.3.1. Nothing changed in git: the tag was already there. But look at `dev`: it still has the bug.

> **Running now:** integration 1.4.0-dev.1 · QA 1.3.0-rc.2 · UAT 1.3.1 · **production 1.3.1**

**Next:** one place still has to hear about the fix.

**Picture**, in the Human terminal:

```bash
task diagram -- 15
open "$(task work-log)"/step-15/*
```

## Step 16. Bring the fix back into dev: v1.4.0-dev.2 (slide 31)

**The story.** Users are fine, but `dev` never got the fix: it went straight into `main`. The human merges `main` back into `dev`, and all four lines of
`backlog.txt` finally have a ✅.

**The idea: a fix is only finished when it is everywhere.** Without this back-merge, 1.4.0 would be built from a `dev` that still drops late records, and the bug
would return to production. It is easy to forget, because nothing looks broken.

**Human**, as release manager: look at `dev` as it is now, and merge `main` into it (021). It stops with `CONFLICT` in `VERSION`: `dev` says 1.4.0, `main` says 1.3.1. That is
expected.

```bash
# before: dev still says the bug is live
git show origin/dev:app/backlog.txt
# back-merge main into dev (021)
git switch dev
git pull --ff-only
git merge --no-ff origin/main -m "chore: back-merge main into dev after 1.3.1"
```

**Human**, as release manager: keep the higher number, as in step 4, and finish the merge. A back-merge has no pull request, so nothing checks that number before it is on `dev`; semantic-release refuses
a wrong one only afterwards. Compare it with the log before you push. Counted from 1.3.1, the only thing that `dev` has extra is the `feat`, so 1.4.0 is right.

```bash
echo 1.4.0 > VERSION
git add VERSION
git commit -m "chore: back-merge main into dev after 1.3.1"
# expect: one feat, so 1.4.0 is right
git log --oneline --no-merges v1.3.1..dev
```

**Human**, as release manager: push it, and wait for the second build on the way to 1.4.0.

```bash
git push
task wait:tag -- v1.4.0-dev.2
task wait:image -- v1.4.0-dev.2
task wait:deploy -- v1.4.0-dev.2
# after: dev has both the fix and the Excel export
cat app/backlog.txt
git log --graph --oneline --decorate origin/main origin/dev
```

**What just happened.** `dev` has everything that production has, plus the Excel export. The next release can start from here.

> **Running now:** **integration 1.4.0-dev.2** · QA 1.3.0-rc.2 · UAT 1.3.1 · production 1.3.1

**Next:** the Excel export is still waiting on `dev`. Release it.

**Picture**, in the Human terminal:

```bash
task diagram -- 16
open "$(task work-log)"/step-16/*
```

---

# Chapter 4: The next release

Three of the four things that we started with are in production. The Excel export is not: it has been on `dev` since step 12, and the hotfix went past it on purpose. In this chapter it gets its turn. The slides end before this; the
commands are those of steps 6 to 11, so you see that a second release is the same work, and less of it.

## Step 17. The Excel export goes live: v1.4.0

**The story.** Production is quiet again, and users ask for the Excel export. The human cuts the next release from `dev`. This time QA finds nothing, so the first candidate is also the last one.

**The idea: finished is not the same as live.** The Excel export was built, reviewed and merged in step 12, and no user has seen it yet. Its ticket says "On dev", not "Done". Only a release changes that. And because the hotfix came back into
`dev` in step 16, 1.4.0 holds that repair too.

**Human decision, as release manager:** this state of `dev` is worth releasing.

**Human**, as release manager: cut the branch. GitHub names the candidate, and QA gets it.

```bash
git fetch origin
git switch --no-track -c release/1.4.0 origin/dev
git push -u origin release/1.4.0
# the commits that decide the version. Expect: one feat since 1.3.1
git log --oneline --no-merges v1.3.1..origin/release/1.4.0
task wait:tag -- v1.4.0-rc.1
# expect: "nothing was built", and the digest of 1.4.0-dev.2
task wait:image -- v1.4.0-rc.1
# expect: deployed: qa 1.4.0-rc.1 http://localhost:8002 (health: ok, ..., before: 1.3.0-rc.2)
task wait:deploy -- v1.4.0-rc.1
```

**Human**, as release manager: open the change request.

```bash
NEXT_CR=$(gh issue create --title "CR: release 1.4.0 to production" --body "Contents: Excel export (APP-2). Risk: low. Rollback: go back to v1.3.1.")
echo "$NEXT_CR"
```

If you close this terminal along the way, set it again with:

```bash
NEXT_CR=$(gh issue list --search "CR: release 1.4.0 in:title" --json url --jq '.[0].url')
echo "$NEXT_CR"
```

**Human decision, as QA lead:** the candidate has no bugs that matter.

**Human**, as QA lead: see what is new compared with production, clear it, and give it to UAT.

```bash
git diff v1.3.1 v1.4.0-rc.1 -- app/backlog.txt
gh issue comment "$NEXT_CR" --body "QA: v1.4.0-rc.1 cleared. It goes to UAT."
# expect: deployed: uat 1.4.0-rc.1 http://localhost:8003 (health: ok, ..., before: 1.3.1)
task deploy -- uat 1.4.0-rc.1
```

**Human decision, as UAT reviewer:** this is what users need.

**Human**, as UAT reviewer: read it, here or on http://localhost:8003, and sign it off.

```bash
git show v1.4.0-rc.1:app/backlog.txt
gh issue comment "$NEXT_CR" --body "UAT: v1.4.0-rc.1 signed off."
```

**Human decision, as CR approver:** 1.4.0 goes out.

**Human**, as CR approver: approve, and open the pull request from the release into `main`.

```bash
gh issue comment "$NEXT_CR" --body "CR approved. Shipping v1.4.0-rc.1 as v1.4.0."
SUMMARY=$(task pr:summary -- release/1.4.0 --base main)
echo "$SUMMARY"
gh pr create --base main --head release/1.4.0 --title "chore(release): 1.4.0" --body "Ships v1.4.0-rc.1. $NEXT_CR

$SUMMARY"
```

**Human**, as release manager: check the version once more. If this warns, do not go on.

```bash
# expect: no fail. As in step 10, checks can be there more than once
task wait:checks -- release/1.4.0
# expect: one feat, and 1.4.0 twice
task pr:check -- release/1.4.0
```

**Human**, as release manager: merge it into `main` (022), check that it is exactly what UAT signed off, and publish it.

```bash
gh pr merge release/1.4.0 --merge --subject "chore(release): 1.4.0"
task wait:tag -- v1.4.0
# expect: "nothing was built", and the digest of rc.1
task wait:image -- v1.4.0
# the commits that decide the version: one feat since 1.3.1
git log --oneline --no-merges v1.3.1..origin/main
# expect: no output, so main has the same files as rc.1
git diff v1.4.0-rc.1 v1.4.0
gh release create v1.4.0 --verify-tag --title "v1.4.0" --generate-notes
```

**Human**, as release manager: put it in production. If it is not healthy, 1.3.1 comes back by itself, and you stop here.

```bash
# expect: deployed: production 1.4.0 http://localhost:8004 (health: ok, ..., before: 1.3.1)
task deploy -- production 1.4.0
```

**Human**, as release manager: bring `main` back into `dev` (023), and tidy up.

```bash
git switch dev
git pull --ff-only
git merge --no-ff origin/main -m "chore: back-merge main into dev after 1.4.0"
git push
git push origin --delete release/1.4.0
git branch -D release/1.4.0
gh issue close "$NEXT_CR" --comment "v1.4.0 is live."
# expect: no output, so main and dev have the same files
git diff origin/main origin/dev
# expect: four lines with a ✅
git show origin/main:app/backlog.txt
```

**What just happened.** Everything that was on `dev` is live, and all five tickets are done. Nothing was built in this step: the image that integration has been running since step 16 went to QA, UAT and production, and only got new names.

> **Running now:** integration 1.4.0-dev.2 · **QA 1.4.0-rc.1** · **UAT 1.4.0-rc.1** · **production 1.4.0**

**Next:** nothing. Look back at what you have seen.

**Picture**, in the Human terminal:

```bash
task diagram -- 17
open "$(task work-log)"/step-17/*
```

---

## What to take away

**Did it all work?** Compare your copy with the [expected results](expected-results.md).

**Keep the work log.** Write what you noticed in `notes.md`, in the folder that `task work-log` prints. Then add everything to `dev`. (If Claude played the story, it has done this.)

```bash
# in adlc-walkthrough. Look first: your commands are in it, so also a password if you typed one
cat "$(task work-log)/commands-by-hand.txt"
```

Take out what should not be on GitHub. Then:

```bash
git switch dev
git add work-log/
git commit -m "docs: add the work log of $(basename "$(task work-log)")"
# a docs commit: GitHub runs the checks, and makes no tag
git push origin dev
```

**Where does a fix go?** (slide 32)

| The bug is in | Branch from | PR into | Then |
|---|---|---|---|
| `dev` only | `dev` | `dev` | nothing extra |
| a release candidate | `release/X.Y.Z` | `release/X.Y.Z` | new rc, forward-merge into `dev` |
| production, and it cannot wait | `main` | `main` | new patch version, back-merge into `dev` (and into `release/X.Y.Z` if one is open) |
| production, while a release is on `main` but not live yet | wait | - | finish going live, or roll back and revert on `main`; then hotfix |

**Who did what?** Agents wrote code, tests and PRs, and resolved the conflict. Versions followed from the
commit messages by a fixed rule. The human made the decisions: merge, cut, clear, sign off, approve.

**What takes over the typing, and what stays with a person?** See [who does what](../guide/who-does-what.md), step by step.

## If something goes wrong

- **A check is red**: `gh pr checks <branch>` gives its link. Run the task with the same name yourself: `task test`, `task lint` or `task pr:check`. On a free plan a red check does
  not stop a merge in a private repo, so you have to.
- **`task wait:tag` finds no tag**: `gh run list` shows whether GitHub is still busy or stopped. If the number differs from `VERSION`, the log says so.
- **The job `image` is red**, or `task wait:image` fails: repair it first, because without the image there is no deploy. "denied" means that images of an older copy are in the way: delete them at
  `https://github.com/users/<you>/packages/container/adlc-walkthrough/settings`, with "Delete this package" at the bottom. If the checks run on your own computer, Docker may be off. Then run it again: `gh run rerun <id> --failed`.
- **`task deploy` or `task wait:deploy` fails**: the version from before is back, or the environment is empty if nothing ran there yet. The log of the run says why: Docker is off, the port is in use, or the version is not healthy.
  "No result" is something else: the deploy can still be busy. Look at that run before you ask again.
  "HTTP 500" is an error of GitHub itself: `task deploy` asks up to three times, as long as no new deploy has started. If it still fails, look at `gh run list` a few minutes later, and give the same command again only if there is no new deploy in it.
- **A version is healthy, but wrong**: [roll back](../guide/rolling-back.md).
- **`gh pr merge` says the PR is not mergeable** right after a push: GitHub is still checking. Wait a few
  seconds and run it again.
- **`task setup:walkthrough` stopped halfway**: fix what it says and run it again. It only makes what is missing.
- **The rebase is a mess**: `git rebase --abort` puts Agent 1's branch back as it was.
- **`No module named pytest`, or "coverage is missing"**: that folder is not set up yet. Run `task setup` in it.
