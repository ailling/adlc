# CLAUDE.md

This repo is a learning tool. The person is building up a release process one stage at a time
(`guide/maturity-stages.md`) and must understand each stage before the next.

- Build only the current stage. Never add a later stage's pieces, extra scripts, extra docs or
  "while I'm here" tooling. If something later would be useful, say so in one line; do not build it.
- Keep each change small enough to read in a few minutes. Prefer one obvious file over several.
- Explain what a change does and why in plain words when it is done.
- Helper commands are tasks, not shell scripts: the everyday ones in `Taskfile.yml`, the others in `tasks/`, one file per
  subject. Tasks are silent; print a command only if the person needs to see it, and say why next to it.
- Add an executable `.sh` file only for something a task cannot do, and say why at the top of the file (e.g.
  `scripts/install-task.sh`: `task` cannot run before it is installed).
- `VERSION` holds the version this branch is building (`guide/versioning.md`). A change that makes the next version a different one changes the file in the same
  pull request. Open pull requests with `task pr`, with all its options. If it or `task pr:check` warns about the version, stop and ask the person: never change `VERSION`,
  a title or a commit type to make the warning go away.
- The author of a pull request never does its review: a person or a separate agent does, starting with `task pr:check -- <branch>`. The agents are in `.claude/agents/`, one per role (`guide/agents.md`);
  a change to one, or to `.claude/hooks/role.py`, changes that page too.
- Everything has one place: `guide/` says why, `walkthrough/` shows it happening, the rest is the app and its guardrails.
  The main `README.md` stays short and links to them.
- `plans/` and `write-up/` (the drafts of the articles) are private notes: git ignores them, so a copy does not have them. Nothing else links to them.
- Open tickets are in `plans/`. When one is implemented, set its status to done with the date and move it to `plans/history/`;
  anything left over goes to an open ticket first.
- Real work has its ticket in Linear, and commits use its id (`APP-12`); never invent one. `tickets-to-import/` is not kept up to date: it only holds the five tickets of the
  story, to fill a new Linear team with `/import-tickets`. The number of the file is the number in Linear. `plans/` is for ideas and decisions.
- What the person still has to review is in `plans/review/`, one file per subject with what to read and what to look for. They delete it, or ask for it, when it is done.
- Markdown file names are lower-case (`walkthrough/steps-by-hand.md`). `README.md` is the only exception (and this
  file, because Claude Code looks for `CLAUDE.md` by that name).
- The app stays tiny: `app/backlog.txt` (one line per idea, feature or bug, with a status icon; `guide/setup.md` says what they mean) served by `app/server.py`.
- Every commit message is a [Conventional Commit](https://www.conventionalcommits.org), as in `guide/commit-messages.md`:
  `type(APP-n): what changed`, or `type: what changed` without a
  ticket. `feat`, `fix` and `perf` need a ticket; never invent one. This includes PR titles, squash and merge commits
  and reverts. Run `task lint` before every push; if it refuses a message or the code, fix that, do not loosen the rules.
- Normal pushes to origin are allowed, including to `main`. Never force-push, and never make or push a version tag:
  in a copy GitHub does that (`task tag`), and in `adlc` itself the person. One exception: when the person runs `/walkthrough`, do the merges and pushes its current step lists.
- `task git:prune` only looks; with `YES=1` it deletes local branches and worktrees. That is for the person, unless they ask for it.
- Never read, print or change `.env*`.
- `task setup:walkthrough` pushes a tag and the branch `dev`: run it only as step 0 of `/walkthrough`. Never delete a copy that the walkthrough was played in, here
  or on GitHub, and never run `task walkthrough:new`, `walkthrough:remove` or `linear:reset`; the person does that.
