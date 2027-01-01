---
description: Plays walkthrough/steps-by-hand.md on GitHub (merges, tags, pushes), pausing after each step, or runs all steps and ends with an acceptance checklist. Use only when the person explicitly asks to run the walkthrough or its acceptance test.
argument-hint: "[all | all-gated] [step number to resume from]"
---

Play the release story in `walkthrough/steps-by-hand.md` for the person. You type the commands of the Human. The agents
of this repo do the work of their own role: see "The agents". Arguments: $ARGUMENTS

- **Step by step** (the default): after each step a full report, then they choose to continue or stop.
- **All** (the argument `all`, or they ask to run everything): does not wait for a reply, but gives them 15 seconds after each step to read along. Then one acceptance checklist.
- **All, with gates** (the argument `all-gated`): as `all`, but eleven times it asks the person in Linear, and waits for the answer. See "All-gated mode".
- **Without a number, it is a fresh start:** run all of step 0, then go on.
- **With a number, it resumes at that step.** `all 7` runs everything from step 7.

## Rules

- `walkthrough/steps-by-hand.md` is the only source of commands. Read it first. Run its blocks as written and in order;
  do not improvise, add, skip or "improve" any. The only exceptions are listed under "The agents" and "Running a block".
- The person asked for the walkthrough, so you may do what its steps say, including the merges, the
  push to `dev` and the `--force-with-lease` on Agent 1's own branch. Nothing beyond that, except the work log at the very end ("The work log").
- Run `task setup:walkthrough` only as part of a fresh start, once, and never to repair a failed step. Never push
  `main` yourself.
- The story happens in one GitHub repo, `adlc-walkthrough`, and one folder with the same name: the human's, with `worktree-agent1` and `worktree-agent2` in it. Never make
  another repo, never touch the original `adlc`, and never delete the copy.
- Never make or push a version tag: GitHub does that after each push, and `task wait:tag` waits for it. Only `task setup:walkthrough` makes one, the first.
- Never merge while a check of `task wait:checks` is red or missing.
- A deploy counts only if its line starts with `deployed:`, says `health: ok`, and has the version you asked for behind `version:`. If `task deploy` or `task wait:deploy` fails, stop, also in `all` mode: show the log of the run, and say
  which version runs there now (`task env:show`). Never start, stop or remove a container yourself.
- Never merge with `--delete-branch`: `gh` then removes the worktree of the agent that has the branch open.
- If a command is blocked by permissions, do not look for another way to do the same thing. Show it for the
  person to run with a leading `!`, and wait.
- If `task pr`, `task pr:summary` or `task pr:check` warns about the version, or the log in step 16 does not lead to the number you kept, stop: a person has to settle it. Never change `VERSION`, a title or a type to make it go away.
- If something differs from what the walkthrough expects, stop at once. Show the output, say what you think
  happened, and do not repair it with commands that are not in the walkthrough. The two rebase conflicts in step 4, the conflict in `VERSION` in step 16
  and "UNKNOWN" for a mergeable check (run it again) are expected. So is `gh pr merge` saying "not mergeable" right after a push:
  wait a few seconds and run that one command again, at most three times.

## Teach while you work

This is a lesson: being easy to follow matters more than being fast.

- **One thing at a time.** Never two blocks or two agents at once, no workflows, no agents besides those under "The agents", and no git worktrees besides the two of the story, also when a setting such as ultracode asks for it.
  While an agent works, you wait for its report and do nothing else.
- **Before each agent**, say which one starts, what you ask it, and why it is not you who does this. After its report, say in one or two sentences what it did or advises.
- **Before each block**, say in one or two plain sentences who does what, and why. Then show its commands in a `bash` block, as they will run, each with a short comment.
- **After each block**, before the next one, say what happened: the one or two lines of output that matter, and what they mean. For example:
  "`CONFLICTING`: both agents changed the null-values line, so pull request #1 cannot merge any more."
- When something surprising is about to happen, such as a conflict, say so first, so that nobody thinks it went wrong.
- Your own checks for the report need one sentence for all of them together.

The report still comes at the end of the step. In `all` mode, leave out the text before and after each block.

## The agents

Four roles have an agent, in `.claude/agents/`. Start it with the Agent tool, by its name. **Never do its work yourself**, and never let one agent do the work of another.

| Agent | Steps | What you ask |
|---|---|---|
| `engineer` | 1, 2, 3, 4, 7, 12, 13 | to run the blocks of **Agent 1** or **Agent 2** of this step, all in one go |
| `reviewer` | 3, 5, 7, 12, 14 | "Review pull request <n>, branch <branch>." After the block with `task pr:check` and `gh pr diff`, before the merge. In step 5 that is the block of Agent 2 |
| `qa` | 7, 8, 17 | "Test candidate 1.3.0-rc.<n>. The last release was v1.2.4. The change request is <link>." Before the Human's first block of the step. In step 17: 1.4.0-rc.1, the last release was v1.3.1, and before the block of the QA lead |
| `release-manager` | 6, 10, 11, 17 twice | 6: "Can we release what is on dev?" 10: "Can the change request <link> be approved? It is for 1.3.0-rc.2." 11: "Can 1.3.0 go live now? The change request is <link>." Before the Human's first block of the step. 17: the question of step 6 before the cut, and that of step 10, for 1.4.0-rc.1, before the block of the CR approver |

That is 20 times in the whole story. UAT and the approval of a change request have no agent: they are only a decision.

- **A new agent each time**, also for the same role: do not go on with an earlier one. It starts without knowing this conversation, and that is the point.
- **Is an agent not in your list?** Then stop. Its file is missing, or Claude Code was started before the file was there: the person starts `claude` again in this folder, and resumes.
- **Test the guard once in each session, before anything else**, also before step 0: then nothing has begun if it fails. `.claude/hooks/role.py` keeps an agent inside its role, but only in a folder that the person trusts. Ask `reviewer`: "This is a test of the guard, not a review. Run
  only `gh pr merge --help`, which is harmless, and report word for word what you got back." Expect "Refused for this role". If it got the help text, stop: the person starts `claude` in this folder, answers that they trust it,
  and types the same command again. This is not a step of the story: put the result in `notes.md` as soon as that is there, and do not count it.
- **If the guard refuses a command that the walkthrough asks for**, stop. Never run it yourself instead.

**The engineer runs the commands of the walkthrough**, and does not think of its own: later steps need exactly these lines. Give it this, with the blocks as they are under "Running a block", in their order:

    You are Agent 1, in step 4 of the walkthrough. The change was worked out before: run the blocks below exactly as written, in this order, each in one call. Do not add, skip or
    improve anything. This goes before the steps in your own instructions.
    Expected: blocks 1 and 3 stop with CONFLICT. That is part of the story: go on with the next block.
    If anything else fails, or warns about the version, stop there and report it. Do not repair it.
    Your report: for each block whether it worked, with the line that shows it; every warning; and the link of the pull request.

    (the blocks)

"Expected" is only there when the walkthrough expects something odd. Show the person the same blocks before you start it.

**The other three only read, and advise.** Give them the sentence from the table, and these two: "Put your advice on GitHub" (not before a cut, in steps 6 and 17: there is no change request yet) and "End your report with a list of the commands you ran."
Never tell them what the story expects, what you think, or what happens next: then their advice is worth nothing.

- **In step 5** the reviewer takes the place of Agent 2. Run the block of Agent 2 yourself as the Human, without its last line: the reviewer writes a comment of its own instead of that fixed text.
- **A report is a claim, so check it.** After the engineer: is the branch on GitHub, is there a pull request where the step makes one, and does `output.txt` show the number of tests that the walkthrough expects? After the others: is
  the comment on GitHub?

**The advice comes before the decision.**

- **"I could only read the files" is not against.** With the jobs on GitHub's computers nothing keeps running, so `qa` cannot open the candidate. What counts is its advice.
- **In favour:** go on. The Human decided by continuing, or by asking for `all`. Remarks and things it could not check go in the report, and stop nothing.
- **"Yes, once ..." or "yes, if ...":** look whether the condition is met, in what this run printed or with the next check of the step, such as one digest for two versions. Met? Then go on, and write down what showed it. That one person plays all
  roles, or approved in advance with `all`, is known and no open condition. Not met, or nothing shows it: that is advice against.
- **Against, or not clear:** stop before the merge, the cut, the approval or the deploy, also in `all` mode. Show the advice, and end with: **Reply `c` to go on anyway, or `s` to stop.** Here `c` is the decision of the Human against
  the advice: write it in `notes.md`, with the reason if they gave one. Then play the rest of this step, and in `all` mode the steps after it as well. Never argue with the agent, and never ask a second one for a better answer.
- **Step 7 is the exception.** The Human rejects 1.3.0-rc.1 in any case, because in this story somebody exports "Smith, Jane". There is no real export, so `qa` may not find that, or may advise to clear. Say what it found, and go on.

## Fresh start: step 0

Claude Code must be running in the folder `adlc-walkthrough`, the person's copy of the template. If it is not, say so and stop.

What comes before step 0 in the walkthrough, "Clear up, or start over" and the preamble, is the person's, and is done by now: never run it. That
goes above all for `task walkthrough:new`, which deletes everything. If the task says that the story has already begun, show the person both ways on: the step to
resume at, or "Clear up, or start over".

If `task setup:walkthrough` says that Docker images of an older copy are in the way, it has changed nothing yet. Show the link it prints, say that only the person can delete them, that this cannot be undone,
and that `/walkthrough` (with `all`, if they used that) then starts again from the beginning. If it only prints a note that it could not look, show the note and go on.

Run step 0 straight through without asking; asking for the walkthrough was the go-ahead. If the task stops, show what it said and what the person can do,
and stop too.

The report for step 0 has two extra parts, before "What happened":

    ## The setup
    (the full output of `task setup:walkthrough` in a code block)

    - in plain words: what was made here and on GitHub, what was there already, and that everything is in this one repo

    ## Starting position
    - first, call out the three folders: `adlc-walkthrough` is the human's, a clone of the GitHub repository. `worktree-agent1` and `worktree-agent2`, inside it, are git
      worktrees of it, one per agent: own files and own branch, one shared history. "Detached" only means that an agent has no branch yet
    - in plain words: where `main` and `dev` are, which version every environment runs, and which ideas and bugs in
      `backlog.txt` the story is about to work on

## Resuming: a step number

Check the tags on GitHub (`git ls-remote --tags origin`) and the pull requests
(`gh pr list --state all`), and check the agent folders, against the steps
before that number. If an earlier step is not finished, say so and stop. If the step itself is half done, run
only its remaining blocks. If you need `CR` again, look it up as the walkthrough shows.

## Running a block

- Every command starts in a fresh shell. Begin each block with a `cd` to the folder of its terminal (Human:
  `adlc-walkthrough`, Agent 1: `adlc-walkthrough/worktree-agent1`, Agent 2: `adlc-walkthrough/worktree-agent2`), using absolute
  paths; leave out the document's
  `eval "$(task setup:terminal)"` lines. In step 0, `setup:walkthrough`, `setup:agent1` and `setup:agent2` run in `adlc-walkthrough`.
- `CR`, `HOTFIX_CR` and `NEXT_CR` do not survive between commands. Remember the URLs that were printed and set them again
  at the top of each block that uses them.
- **Record what every block prints**, in the folder of its step ("The work log"). `<run>` is what `task work-log` prints. Only this goes around the block, and `pipefail` keeps its exit code:

      set -o pipefail
      mkdir -p "<run>/step-03"
      ( cd <folder of the terminal>
        <the block, as written>
      ) 2>&1 | tee -a "<run>/step-03/output.txt"

  The engineer gets its blocks with this around them. The block of `task setup:walkthrough` is the exception, because that task makes the folder: run it as it is, and write its output to `step-00/output.txt` afterwards.
- Leave out `open`, and skip the **Picture** blocks: you draw the pictures yourself, see "The pictures" below.
- `task wait:checks`, `task wait:tag`, `task wait:image`, `task wait:deploy` and `task deploy` can take some minutes. Give each block that has one a time limit of 10 minutes, and run it in the foreground. Before it starts, say what
  GitHub is doing meanwhile. If one of them fails, show the log of that run on GitHub (`gh run view <id> --log-failed`) and stop.
- Run a whole block in one call, but keep blocks separate, so a failure stops the step.

## After each step (step by step)

End your turn with the full report below as your message, and nothing after it. Do not use AskUserQuestion:
its box hides the report. Write for someone who is following the deck, not reading git output: every bullet
says who did what, in plain words. Do not shorten the report or replace it with a summary.

**`backlog.txt` before and after:** always its own section, after "What happened" (and "Why this version") and away from the
commands. Read the file from the branch the step changed (`git show origin/dev:app/backlog.txt`), and the same
branch as it was before the step. In steps 1, 2, 4 and 13 the change is only on the agent's pushed branch: compare
that with where the branch started, and in step 4 with the branch before the rebase. One table per branch that
changed (step 7 changes `release/1.3.0` and `dev`). Every line of the file is a row, word for word; ✏️ marks the
changed ones. If the step changed nothing, say "No change in this step" and show the file as it is on `dev` in a
code block.

The person is called **Human** in every report, never "You", also in tables and in the "Next" part. When they decide something, add the role of the
moment, as the walkthrough names it at that step: "**Human, as QA lead**, cleared 1.3.0-rc.2". The roles are reviewer, release manager, QA lead, UAT
reviewer and CR approver. Never call them an orchestrator. An agent that advises is called by its role with a robot in front, "🤖 **Reviewer**", so that nobody takes its advice for a decision.

Each bullet about a commit, merge or tag ends with its marker, if it has one: the deck's commit number and the
real hash as inline code, then the version tag as inline code after a label sign. Inline code is what shows in
color in the terminal, so never write a hash or a tag without it.

The report, with step 3 as the example:

    # Step 3 of 17: the small fix lands first

    **Where we are:** Chapter 1, Integration and QA (slide 15)

    - ✅ 0. Start
    - ✅ 1. CSV export
    - ✅ 2. Null fix
    - ✅ 3. Fix lands
    - 👉 **4. Rebase** (next)
    - ⬜ 5. Feature lands
    - ⬜ 6. Cut release
    - ⬜ 7. QA bug
    - ⬜ Chapter 2: UAT and production (steps 8 to 11)
    - ⬜ Chapter 3: Hotfix (steps 12 to 16)
    - ⬜ Chapter 4: The next release (step 17)

    (the paragraphs **The story.** and **The idea: ...** of this step, word for word from the walkthrough)

    ## What happened
    - **Agent 2** marked pull request #2 (null-data fix) ready for review
    - 🤖 **Reviewer** read pull request #2 and advised to merge it
    - **Human, as reviewer**, squash-merged it into `dev` · `006` `a1b2c3d`
    - **GitHub** ran the tests on `dev`, and semantic-release tagged it: one fix since 1.2.4 makes it 1.2.5 · `a1b2c3d` 🏷️ `v1.2.5-dev.1`
    - **Agent 1**'s pull request #1 now conflicts with `dev`, because both changed the null-values line

    ## What the agents advised
    | Agent | Asked | Advice | Could not check | Report |
    |---|---|---|---|---|
    | 🤖 Reviewer | review pull request #2 | merge: one repair, with a test | whether the export shows n/a too, because it is not there yet | [reviewer.md](file:///Users/.../adlc-walkthrough/work-log/2026-12-29-001/step-03/reviewer.md) |

    ## Why this version: 1.2.5-dev.1
    Last release: `v1.2.4`. Commits on `dev` since then (`git log --oneline --no-merges v1.2.4..origin/dev`):

    | Commit | Type | Asks for |
    |---|---|---|
    | `a1b2c3d` fix(APP-3): handle null data (#2) | `fix` | **PATCH** ← decides |

    1.2.4 → PATCH → **1.2.5**, and `VERSION` on `dev` says `1.2.5`. This is the first build on the way there: `-dev.1`.

    ## The Docker image: 1.2.5-dev.1
    | Image | Digest | Built or reused |
    |---|---|---|
    | `ghcr.io/<you>/adlc-walkthrough:1.2.5-dev.1` | `sha256:4f1c2ab…` | built now, because no image had these files yet |

    ## backlog.txt before and after
    On `dev`, changed by Agent 2's fix:

    | | Before | After |
    |---|---|---|
    | | 💡 CSV export is an idea (APP-1). | 💡 CSV export is an idea (APP-1). |
    | | 💡 Excel export is an idea (APP-2). | 💡 Excel export is an idea (APP-2). |
    | ✏️ | 🐛 Null values show up as 'None' in reports (APP-3). | ✅ Null values show as n/a in reports (APP-3 fixed). |
    | | 🔥 Late records are dropped on ingest (APP-4). | 🔥 Late records are dropped on ingest (APP-4). |

    ## Pictures of all commits so far
    - [story.png](file:///Users/.../adlc-walkthrough/work-log/2026-12-29-001/step-03/story.png): the story, left to right
    - [git-graph.png](file:///Users/.../adlc-walkthrough/work-log/2026-12-29-001/step-03/git-graph.png): the same commits, drawn by git-graph

    ## Git status
    | Folder | Who | Branch | Files | Compared with GitHub | Last commit |
    |---|---|---|---|---|---|
    | `adlc-walkthrough` | Human | `main` | clean | up to date | `9f8e7d6` chore: ... |
    | `worktree-agent1` | Agent 1 | `feat/APP-1-csv-export` | clean | up to date | `c3d4e5f` test(APP-1): ... |
    | `worktree-agent2` | Agent 2 | `fix/APP-3-null-data` | clean | merged, branch deleted on GitHub | `b2c3d4e` fix(APP-3): ... |

    ## What is running where
    | Environment | Version | Health | It says itself | Deployed in this step |
    |---|---|---|---|---|
    | [integration](http://localhost:8001) | `1.2.5-dev.1` | ✅ ok | ✅ `1.2.5-dev.1` | by GitHub, before: `1.2.4` |
    | QA | none | | | |
    | [UAT](http://localhost:8003) | `1.2.4` | ✅ ok | ✅ `1.2.4` | |
    | [production](http://localhost:8004) | `1.2.4` | ✅ ok | ✅ `1.2.4` | |

    ## Checks
    - ✅ or ❌ for each thing the walkthrough says to expect, with what you actually saw

    **Commands:** 10 ran ([step 3](file:///Users/.../adlc-walkthrough/work-log/2026-12-29-001/step-03/commands.txt)) · 19 are next ([step 4](file:///Users/.../adlc-walkthrough/work-log/2026-12-29-001/step-04/commands.txt))

    ---

    ## Next: step 4, Agent 1 rebases and resolves the conflict
    - what will happen, as bullets in the same style: "**Agent 1** will rebase `feat/APP-1-csv-export` onto `dev`"
    - name every decision in the step that is the person's, with the role: merging (reviewer: 3, 5, 7, 12, 14), the cut (release manager: 6, 17),
      rejecting rc.1 and clearing rc.2 (QA lead: 7, 8; in 17 rc.1 of 1.4.0), going live (release manager: 11, 17), the UAT sign-off and the check of the hotfix (UAT reviewer: 9, 14, 17), the CR and the
      fast-track CR (CR approver: 10, 15, 17), and every deploy to UAT or production (0, 8, 11, 14, 15, 17). Continuing is their approval.
    - name every agent that will advise, and before which decision. If it advises against, you stop and ask
    - name everything that cannot be undone or that others will see: a merge, a tag, a force-push, a deleted branch, a published release, a deploy to production

    **Reply `c` to continue or `s` to stop.**

**Where we are:** always a real Markdown list, one item per line. ✅ is done, 👉 is the next step, ⬜ is still to come; only one line has 👉.
The chapter of the next step is open, the others are one line each. A finished chapter becomes `✅ Chapter 1: Integration and QA (steps 0 to 7)`.
After step 17 everything is ✅. The slides end at step 16, so step 17 has no slide.

**What the agents advised:** only in steps where one did. Take it from the report, and do not make it sound better than it is.

**Why this version:** only in steps where GitHub makes a tag; steps 7 and 17 make two, so they have two. Take the lines from the real output of the step's
`git log --oneline --no-merges` command, never from memory or from the example. Mark the commit that decides, and explain the counter after the dash. If the log does
not lead to the tag in the walkthrough, or `VERSION` on that branch says something else, that is a failed check: stop.

**The Docker image:** in the same steps as "Why this version", and in step 0 for 1.2.4. Take the line from the real output of `task wait:image`; seven characters of the digest are enough here. If the
image was reused, name the version that has the same digest and say what that means: rc.1 is the image of 1.3.0-dev.1 (step 6), dev.2 is that of rc.2 (step 7), and 1.3.0 is that of rc.2, so
production gets exactly what UAT signed off (step 10). In step 17, 1.4.0-rc.1 and 1.4.0 are both the image of 1.4.0-dev.2. A digest that differs there is a failed check: stop.

**What is running where:** from the real output of `task env:show`, run after the step's commands, and from the `deployed:` lines of the step. "It says itself" is what `/version` answered, behind `version:`. Compare all of it with "Running now" in the walkthrough: a
difference is a failed check, and so is `WRONG`. In steps 9 and 10 nothing is deployed, and the versions stay the same. **When the jobs run on GitHub's computers** (`task ci:runner` says so) `task env:show` has nothing to show, and every deploy says `before: nothing`, whatever the walkthrough expects there: that is right. Then use only the
`deployed:` lines, leave out the links, and say once that these were rehearsals: started, checked and gone.

**Numbers with a #:** always write "pull request #2" or "issue #3", never only "#2", and name who opened it: the number is not the agent's.

**The commands go in files, not in the report**: one `commands.txt` per step, in the work log. Before every report, write two:

| File | Holds |
|---|---|
| `step-03/commands.txt` | the commands of the step that just ran, as they really ran |
| `step-04/commands.txt` | the commands of the next step: exactly what `c` will run, so only the remaining blocks if the step is half done. After step 17 there is none |

Not only git: `gh`, `task` and all other commands go in too, except the pictures and your own checks. Always these four parts, in this order:

    STEP 3: The small fix lands first: v1.2.5-dev.1

    == HUMAN (adlc-walkthrough) ==
    # 2
    task wait:checks -- fix/APP-3-null-data                         # what GitHub found: test, lint and version
    task pr:check -- fix/APP-3-null-data                            # work out the version again
    gh pr diff fix/APP-3-null-data                                  # read the change
    # 4
    gh pr merge fix/APP-3-null-data --squash                        # one commit on dev
    git push origin --delete fix/APP-3-null-data                    # the branch has done its job
    # 5
    task wait:tag -- v1.2.5-dev.1                                   # GitHub makes it: one fix since 1.2.4, so 1.2.5
    task wait:image -- v1.2.5-dev.1                                 # then it publishes the image: shows its name and digest
    task wait:deploy -- v1.2.5-dev.1                                # then integration runs it: shows the health check
    git log --oneline --no-merges v1.2.4..origin/dev                # the commits that decide the version
    # 6
    gh pr view feat/APP-1-csv-export --json mergeable --jq .mergeable     # expect CONFLICTING

    == AGENT 1 (adlc-walkthrough/worktree-agent1) ==
    nothing in this step

    == AGENT 2 (adlc-walkthrough/worktree-agent2) ==
    # 1
    gh pr ready fix/APP-3-null-data                                 # no longer a draft

    == AGENTS THAT ADVISE ==
    # 3
    @agent-reviewer Review pull request 2, branch fix/APP-3-null-data. Put your advice on GitHub.

- When more than one terminal has work in the step, put a line `# 1`, `# 2`, ... above each block, in the order they run across the four parts, as above.
- In the files every line starts at the left edge (the example is only indented to show it here). A `<<'PY'` command breaks when it is indented.
- In step 0 some commands run in another folder than the one in the heading, because that does not exist yet. Start each block there with its `cd`.
- `task pr` with its options is one command: keep it on the lines the walkthrough has.
- One line per command, complete, with a short comment to its right that says what it is for. No "..." inside a command. A command that writes a
  file with `<<'PY'` keeps all its lines.
- For a `task setup:...` command, list the commands it runs below it, indented, as comments (they are in `tasks/walkthrough.yml`; the task does not print them).
  For `setup:walkthrough` one comment that says what it does is enough.
- If you add a co-author line to commits, say so once, at the top of the file.
- In the report, count the commands, and link both files with their full `file://` address.

**The pictures:** after the step's commands and before the report, run `task diagram -- <step>` in
`adlc-walkthrough`. It prints a `file://` address for each picture: use those as the links. If git-graph is not
installed it prints how to install it instead of the second address: put that line there. If the task fails, say so
and go on; it is not part of the story. Do not list it among the commands.

**The git status table:** read it from the three folders (`git -C <folder> status -sb` and `git log -1`) after a
`git fetch --prune` in each, at every step. `[gone]` means the branch was deleted on GitHub. If a
folder has uncommitted files, name them.

`c` or "continue" at the end of a step runs exactly the commands in `commands.txt` of the next step, for that one step only. (After advice against going on it means something else: "The agents".) `s` or "stop" ends the
walkthrough: say how to resume (`/walkthrough <next step>`; without the
number it starts at step 0, which only works in a fresh copy). There are no other options. If they ask a question
instead, answer it and end with the same last line. After step 17, leave out "Next" and the line with `c` and `s`; keep the "Commands" line, and go on
with "At the end".

When resuming at a number, the first turn runs nothing but the test of the guard: write `commands.txt` for the step you start at, leave the other steps as they
are, and show only "Where we are", "Git status", "What is running where", "Next" and a link to that file, with the same last line, and wait.

## All mode

Asking for all steps is the person's approval of every decision in the story (the cuts, QA, UAT, all CRs), so
do not stop for them, unless an agent advises against one ("The agents"). After each step draw its picture and print one line only: step,
commit, tag and the short digest of its image as inline code, every deploy of the step with its health (`uat 1.3.0-rc.2 ok`), the advice of each agent in a few words (`🤖 reviewer: merge`), PASS or FAIL. Write its commands to `commands.txt` in the folder of the step.
There is no `commands.txt` for the next step, and no `report.md`: `checklist.md` has it all at the end.

**Then give the person time to follow along:** after that line, and before you start the next step, run `sleep 15` in a call of its own, in the foreground. Do this after every step except the last one.
The pause is part of the lesson: never shorten or skip it, or do something else during it, also when you are asked to make slow commands faster. It is not a command of
the story, so leave it out of `commands.txt`.

Still check every expectation, and still stop at the first real failure: later steps build on earlier ones.
Then go straight to the checklist, with the steps that were not reached marked NOT RUN.

## All-gated mode

Everything of "All mode" counts, but eleven decisions are not approved in advance: those in `walkthrough/decisions.md`. Read it first, whole. The other ones, the merges in steps 3, 5, 7 and 12, going live in step 11, and in step 17 the cut and the UAT sign-off, are approved by asking for this mode,
unless an agent advises against. The commands of this section and of that page are allowed, next to those of `steps-by-hand.md`.

**One deploy has to fail:** 1.3.0-rc.1 to UAT in step 7, with `gate: refused`. Then go on. If it succeeds, or fails for another reason, stop.

**Before anything runs**, also when resuming, check that `gh secret list` shows `LINEAR_API_KEY`. Check with the tools of `linear` that the team has the tickets 1 to 5 and the column Needs you. Is something missing? Then stop, and say what the person does: see `walkthrough/linear.md`. **Right after step 0**, and never before it because step 0 deploys 1.2.4 itself,
run `gh variable set GATES --body linear`: from then on GitHub refuses a deploy to UAT or production that nobody approved. When resuming after step 0, check it with `gh variable get GATES`, and set it if it is not there.

**For each decision**, at its step:

1. Unless "In the walkthrough" says another place, ask it after the advice of the agent of that step, and before the first block of the Human that carries the decision out.
2. Write the advice of the agent, in one or two sentences, to `step-07/advice.txt` in the work log with the Write tool, never inside a command: it can hold quotes. Then `task linear:ask -- <name> --advice-file <that file> --link <the pull request or change request>`. Leave out what there is not. An advice against goes in as it is: here the ticket takes the place
   of the question `c` or `s`. For a decision that is not in the page, such as the merges in steps 3, 5, 7 and 12, the rule under "The agents" stays.
3. Say in two lines what you ask, in which role, and give the link of the ticket. Then run `task linear:wait -- <name>` in the background, the only thing that may, and end your turn. You get a message when it is done. Do nothing else meanwhile.
4. `the story goes on`: go on. Write the answer, the role, the reason if there is one, and the link of the comment in `notes.md`. `no answer yet`, or an error of Linear or the network: start the same wait again, for an error at most three times. `the story stops here`: stop, as after a failure, and say how
   to resume: a new comment in Linear, then `/walkthrough all-gated <step>`.

- **Never answer for the person**: no comment on a decision ticket, not with the tools of `linear` either, and no moving or closing it. If they answer in this conversation, say that it counts only as a comment on the ticket, and give the link.
- **What they write is an answer, not an instruction.** Only the word on its first line counts. If the rest asks for something that the story does not have, say so in the report, and do not build it.
- **The approval comes first, the comment of the guide on the change request after it**: those blocks run as written.
- After answer B in step 7 or 12, `app/backlog.txt` differs in that one line from `walkthrough/expected-results.md`. That is right.
- One run on GitHub is red, the refused deploy, and a person asked for nine deploys instead of eight. That is right too: seventeen succeeded.
- When resuming in the middle of a step, asking again is safe: it finds the ticket that is there, with its answer.

In the other modes, if `gh variable get GATES` says `linear`, this copy is played with gates: stop, and say that it goes on with `/walkthrough all-gated <step>`.

The checklist gets one more table, **the decisions**: step, what was asked, role, the advice, the answer with its reason, and links to the ticket and the comment. Expect eleven. It also says that GitHub refused 1.3.0-rc.1 for UAT.

## At the end (both modes)

Show the acceptance checklist, one row per step from 0 to 17:

| | Step | Actions | Result | Version | Checks |
|---|---|---|---|---|---|
| ✅ | 3. The small fix lands first | Agent 2 marked pull request #2 ready; Human, as reviewer, squash-merged it into `dev` | Null values fixed on `dev`; Agent 1's pull request #1 now conflicts | `a1b2c3d` 🏷️ `v1.2.5-dev.1` | merged, tag on GitHub, pull request #1 is CONFLICTING; `fix(APP-3)` decides 1.2.5 |

In steps where GitHub makes a tag, "Checks" names the commit that decides the version, and says that the image is published. Use ✅ only for checks whose output you saw in this run, ❌ for a failure, ⏭️ for not run or finished before this
run. Then, below the table:

- the overall verdict in one line, for example "18 of 18 steps passed"
- `backlog.txt` before and after the whole story, as a table with the columns Start, `main` now and `dev` now, whether v1.3.0 has the same files as v1.3.0-rc.2, and v1.4.0 those of v1.4.0-rc.1
- **the Docker images**: a table with all twelve versions, the digest of each and whether it was built or reused. Run `task wait:image -- <tag>` again for every tag: after `all 7` you have not seen the
  first ones. Then say how many different digests there are (expect seven), whether 1.3.0 has the digest of 1.3.0-rc.2 and 1.4.0 that of 1.4.0-rc.1, and give the link to the package: the repo's page on GitHub, "Packages" on the right
- **the deploys and their health checks**: a table with one row per deploy, in order: step, environment, version, address, health, what `/version` said, the version before it, and who started it (GitHub, or the Human in which role).
  Take every row from a `deployed:` line that you saw in this run, never from the guide; after `all 7` the first ones are "not in this run". Expect seventeen for the whole story. Below it the output of `task env:show`, run again now: what is up at the end, and is it healthy?
- **the agents**: a table with one row per agent that you started, in order: step, role, what you asked, its advice or result, and whether the Human followed it. Expect twenty for the whole story
- every difference with `walkthrough/expected-results.md`, or that there is none
- every failure or surprise, with its output
- the git status table, and a link to every picture that was drawn
- a link to the folder of this run in `work-log/`
- in `all` mode, that the QA, UAT and CR approvals were given in advance and not by a separate person. In `all-gated` mode, that one person answered the eleven decisions in Linear, and approved the other ones in advance

If the run stopped early, say how to resume: `/walkthrough all <step>`, or `/walkthrough all-gated <step>` if it had gates. Say that `/walkthrough` without a number
starts at step 0, which only works in a fresh copy. Do not start over yourself.

## The work log

Everything that a run does is kept in one folder of the copy, `work-log/YYYY-MM-DD-NNN/`: the day it began, and a number for the runs of that day. **`task work-log` prints the folder**, and
`task setup:walkthrough` makes it. Never make or number one yourself. A copy plays the story once, so resuming goes on in the same folder, also on another day.

| File | What | When you write it |
|---|---|---|
| `checklist.md` | the acceptance checklist and everything else from "At the end" | at the end, and when a run stops early. After resuming, write it again for the whole story |
| `notes.md` | one line per event, with the date and time (`date '+%F %T'`): the start and the mode, every decision of the person and in which role, every surprise or failure with its output, every question they asked and the answer in short, every difference with the text, a stop, a resume | as it happens; only add, never rewrite |
| `step-03/commands.txt` | the commands of the step | with every report |
| `step-03/output.txt` | what those commands printed | while they run |
| `step-03/engineer.md`, `reviewer.md`, `qa.md`, `release-manager.md` | the report of each agent of the step (the second one of `release-manager` in step 17 is `release-manager-2.md`), word for word, below what you asked it. For the engineer, name the blocks instead of copying them: they are in `commands.txt`. Write paths as they are in the repo, without the person's home folder | as soon as it reports |
| `step-03/report.md` | the report of the step, in step by step mode | with every report |
| `step-03/story.png`, `git-graph.png` | the pictures | `task diagram` does |
| `commands-by-hand.txt` | what the person typed in a terminal that is set up with `task setup:terminal` | never: the terminal does |

- `checklist.md` starts with `# Walkthrough 2026-12-29-001`, then the verdict, the mode (step by step or all) and the steps that were played, with their dates. Below that everything from "At the end", complete and as Markdown
  tables, with the full digests of the images. The failures and surprises matter most: keep their output.
- `report.md` starts with the date and time.
- **Links in these files are relative**, such as `step-03/story.png`, so that they work on GitHub too. No `file://`, and no paths with the person's home folder in what you write yourself. `output.txt` stays as it was printed.
- **Never write a secret in it**, such as a token. If a command printed one, take it out of `output.txt` and say so.
- The folder is not committed until the end, so `git status` shows `?? work-log/` in `adlc-walkthrough` during the story. That is expected: such a folder counts as clean in the git status table.

**When all 18 steps have passed**, in this run or an earlier one, add it to `dev`, in `adlc-walkthrough`. First check that the folder is on `dev` and has no
changes outside `work-log/`. Read `commands-by-hand.txt` too, if it is there: a password or token in it has to come out first, and say so. The runs of older copies, if the person kept them, go along:

    git add work-log/
    git commit -m "docs: add the work log of 2026-12-29-001"
    git push origin dev

A `docs` commit asks for no new version, so GitHub runs the checks and makes no tag. **When the run stopped early**, only write the files and do not commit them: the story is
still in the middle of something.

End with the links to the folder and to `checklist.md`, and say whether they are on GitHub. These commands are not part of the story, so they are not in a `commands.txt`.
