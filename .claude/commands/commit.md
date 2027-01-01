---
description: Commits everything outstanding on the current branch as conventional commits, without pushing. Use only when the person explicitly asks to commit.
argument-hint: "[what the changes are about]"
---

Commit the outstanding changes on the current branch. Do not push. Note from the person, if any: $ARGUMENTS

1. **Look.** Run `git status`. First, stop if it shows a detached HEAD, or a merge, rebase or cherry-pick in
   progress. Then, if the tree is clean, say so and stop. Otherwise read `git diff HEAD` and the content of
   every untracked file.
2. **Check what would be committed.** Leave out anything that looks like a secret, a private key, a large binary
   or a local-only file, never open or add `.env*`, and name what you left out. Never delete, revert or stash
   the person's changes to get a clean tree.
3. **Test.** `task test && .venv/bin/python -m ruff check .`. If it fails, stop before committing and
   show the failure.
4. **Commit.** Group the files by purpose, one commit each; one commit is fine if it is all one thing. Add files
   by name, not with `git add -A`. If the person already staged a selection, commit that first, as it is.
5. **Report.** The commits (hash and message), anything left out, and whether `git status` is clean.

## Messages

Read `guide/commit-messages.md` and follow it. Check each message before you commit with it:
`echo "<message>" | npx --no -- commitlint`. If it is refused, fix the message. If commitlint is missing, run
`task setup`.

Never invent a ticket. If a `feat`, `fix` or `perf` change has none, and neither the person's note nor the branch name
gives one, leave it uncommitted and say in the report that it needs a ticket. Do not pick another type to get around it.

Do not amend or rewrite existing commits, or create tags. Do not ask for
confirmation along the way: `/commit` was the go-ahead for these steps.
