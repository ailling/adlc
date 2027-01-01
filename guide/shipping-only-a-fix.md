# "We need the fix now, but not the feature"

Use this page when `dev` holds a fix that users need now, together with a feature that is not ready. In the example, `dev` has the null fix and the CSV export, and production runs 1.2.4.

**Release only the fix, as 1.2.5.** `dev` keeps both, and the export goes out later as 1.3.0. First look at what comes along with the tag of the fix:

```bash
git log --oneline --no-merges origin/main..v1.2.5-dev.1
```

A tag names one commit, and a commit brings **its whole history**. So if the export landed before the fix, the tag of the fix contains the export too.

## Way 1: the tag holds only the fix

The command shows one commit, because the fix landed on `dev` first. Branch from the tag:

```bash
git switch --no-track -c hotfix/APP-3-null-data v1.2.5-dev.1
git push -u origin HEAD
task pr -- --base main
# after the review; a merge commit, not a squash
gh pr merge --merge --subject "chore(release): 1.2.5"
```

`main` now has exactly the files that were tested as 1.2.5-dev.1, `VERSION` included. Go on with [the road of a hotfix](environments.md#a-hotfix): tag, UAT check, change request,
live, and `main` back into `dev`. The commands are in steps 14 to 16 of the [walkthrough](../walkthrough/steps-by-hand.md#step-14-the-hotfix-lands-on-main-v131-slide-29).

**Merge, do not squash.** `dev` already has this commit, and after a merge git sees that. A squash makes a new commit with the same change, and then the back-merge conflicts.

## Way 2: other work came first, so cherry-pick

Copy only the one commit to a branch from `main`:

```bash
git switch --no-track -c hotfix/APP-3-null-data origin/main
git cherry-pick -x <commit of the fix>
# dev was already building 1.3.0, so the fix did not bring a new number
echo 1.2.5 > VERSION
git commit -a --amend --no-edit
# tested on dev does not mean tested on main
task test
```

`-x` writes in the message where the commit came from. From here it is a normal hotfix, with a squash. The copy is a new commit, so expect a conflict in the back-merge, at least in
`VERSION`: [keep the higher number, and check it](versioning.md).

**Does this need an agent?** Only if git stops with a conflict: an agent can then propose a solution, and a person reviews it. A copy without a conflict can still be wrong, for example
when the fix uses something that only exists on `dev`. That is why you run the tests here.

## How to avoid it

- Land small, urgent fixes first, and by themselves. That makes way 1 possible.
- Do not mix a fix with other work in one pull request.
- With feature flags you can release both, with the export switched off.
