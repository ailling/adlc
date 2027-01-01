---
description: Commits everything outstanding on the current branch as conventional commits and pushes the branch to origin. Use only when the person explicitly asks to push.
argument-hint: "[what the changes are about]"
---

Get the current branch clean and onto origin. Note from the person, if any: $ARGUMENTS

1. **Compare with origin first**, before anything is committed. Run `git status`, and stop if it shows a detached
   HEAD, or a merge, rebase or cherry-pick in progress. Then `git fetch origin`. If the branch is on origin and
   only behind, run `git merge --ff-only origin/<branch>`; it keeps local edits, and if git refuses because they
   overlap, stop. If the two have diverged, stop and show both sides
   (`git log --oneline --left-right HEAD...origin/<branch>`).
2. **Commit.** Follow every step of `.claude/commands/commit.md`. If the tree is already clean, go on to step 3.
   If it stopped for any other reason, stop here too.
3. **Lint and push.** Nothing to push: say so. Otherwise `task lint`; if it fails, stop and
   show why. Then `git push -u origin <branch>`, on `main` too. Never force-push,
   push tags, or open or merge a pull request here. If the push is refused, show why and stop.
4. **Report.** The commits (hash and message), anything left out, whether `git status` is clean, and whether
   the branch matches origin.

Do not ask for confirmation along the way: `/push` was the go-ahead for these steps.
