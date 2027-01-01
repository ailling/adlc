# Commit messages

The form of every commit message and pull request title, for people and agents.

```text
feat(APP-1): export reports to csv
docs: explain how to run the tests
```

That is `type(APP-n): what changed`, or `type: what changed` without a ticket: a [Conventional Commit](https://www.conventionalcommits.org). The type decides the next version, and the log shows which ticket asked for each change.

| Type | Use for | Ticket | [Version](versioning.md) |
|---|---|---|---|
| `feat` | something new for users of the app | required | minor |
| `fix`, `perf` | a bug fix, a speed-up | required | patch |
| `docs`, `test`, `refactor`, `build`, `ci`, `chore` | everything else | if there is one | none |
| `revert` | undoing an earlier commit | if there is one | none; the undone commit still counts |

- **Never invent a ticket number.** No ticket for a `feat`, `fix` or `perf`? Make one first.
- **Subject:** start with a verb in lower case, no full stop, at most 100 characters for the whole line. Keep the title of a pull request under about 90, because GitHub adds its number, such as ` (#12)`.
- **Body:** only when the reason is not obvious, after an empty line.
- **Breaking change:** put `!` before the colon (`feat(APP-7)!: ...`) and a `BREAKING CHANGE: ...` line at the end.
- **Merge:** replace the message git suggests: `git merge ... -m "chore: ..."`.
- **Revert:** use `git revert --no-commit <hash>` and then `git commit -m "revert: ..."`. Leave out git's line `This reverts commit ...`: semantic-release counts that as a patch, and `task pr` does not.

## Check it before you push

```bash
task lint
```

It checks the Python code with Ruff, and every commit message that is not on GitHub's `main` yet with commitlint. If all is well, Ruff says `All checks passed!` and commitlint prints nothing. Nothing warns you before you run this.

To try a message before you commit:

```bash
# fails: feat needs a ticket
echo "feat: export data to csv" | npx commitlint
# passes, and prints nothing
echo "feat(APP-1): export data to csv" | npx commitlint
```

To repair the message of your last commit, if you have not pushed it: `git commit --amend -m "..."`.

The rules are in [`commitlint.config.js`](../commitlint.config.js). Whether a type is honest is for the reviewer: a `fix` that quietly adds a feature passes.

## When you merge on GitHub

GitHub runs `task lint` for every pull request, and checks the title too. But it makes the merge commit after those checks. So look at the message yourself:

- **A ticket:** use "Squash and merge", and check that the message is the title of the pull request.
- **A release branch into `main`:** use a merge commit, never a squash. A squash would hide the commits that decide the version: `gh pr merge <branch> --merge --subject "chore(release): 1.3.0"`.

A wrong message on `dev` or a release branch means no version tag, and `lint` stays red there until the next release. On `main` nothing checks it.
