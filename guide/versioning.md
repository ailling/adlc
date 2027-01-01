# Versioning: who picks the number, and who checks it

Read this when you open or review a pull request, or when a tool warns about the version.

> **`VERSION` holds one number: the version that this branch is building.** If your change makes the next version a different one, change the file in the same pull request.

## Which number

Start from the last release and take the **biggest** change since then, once:

| Commit | Part | From 1.2.4 |
|---|---|---|
| `fix`, `perf` | PATCH | 1.2.5 |
| `feat` | MINOR | 1.3.0 |
| any type with `!`, or a line `BREAKING CHANGE: ...` | MAJOR | 2.0.0 |
| `docs`, `test`, `chore` and the others | none | 1.2.4 |

So most pull requests do not touch the file: a second feature on the way to 1.3.0 finds 1.3.0 already there. More: [how version numbers work](../walkthrough/steps-by-hand.md#how-version-numbers-work).

**A conflict in `VERSION`** means that two branches build different versions. Keep the higher number, and then compare it with the commits:

- In a pull request, `task pr:check` does that.
- Merging `main` or a release branch back into `dev` has no pull request. Look at `git log --no-merges <last release>..dev` before you push.

The higher number can still be wrong: if `dev` was building 1.2.5 and `main` has released 1.2.6, `dev` has to say 1.2.7.

**A `revert`** asks for no new version, and the commit that it undoes still counts. So lowering the number gives a warning, and a person decides.

## Three things that say "version"

| | Says | Example | Changes |
|---|---|---|---|
| the file `VERSION` | what this branch is building | `1.3.0` | when a change makes the next version a different one |
| the git tag | exactly which build this is | `v1.3.0-rc.2` | never: a new version gets a new tag |
| an environment | which build runs there | QA runs `1.3.0-rc.2` | at every deploy |

The file never has a suffix such as `-rc.2`. Otherwise the release would have other files than the candidate, and you would ship something that nobody tested.

## Who does what

```mermaid
flowchart LR
    author["🤖 The author<br>writes the commits<br>and VERSION"]
    compare{"⚙️ task pr:<br>do the commits<br>lead to VERSION?"}
    reviewer["👤 The reviewer<br>checks: is each<br>type honest?"]
    person["👤 A person decides<br>which one is wrong"]
    tag["⚙️ the tag<br>v1.3.0-dev.1"]
    author --> compare
    compare -- "yes" --> reviewer --> tag
    compare -- "no" --> person -- "repair it" --> author
    classDef agent fill:#d9f2ec,stroke:#0f8f7a,color:#111
    classDef person fill:#ffe9c7,stroke:#b87a14,color:#111
    classDef tool fill:#e3e6fb,stroke:#4a55c4,color:#111
    class author agent
    class compare,tag tool
    class reviewer,person person
```

- **The reviewer**, never the author, runs `task pr:check` and judges what a tool cannot: is this `fix` really only a repair?
- **semantic-release**, on GitHub after every merge, works out the number once more, and only makes the tag if it agrees. Tags are made in your copy, not in the template `adlc`.

**An agent may not settle a difference.** Either the file is wrong, or a commit has the wrong type. Changing either one makes the warning go away, even when it is the wrong one. The number is a promise to users, so someone has to answer for it.

## Open a pull request

```bash
git push -u origin HEAD
task pr
```

It suggests the branch to merge into and the title; press Enter to accept them. It takes the reason and "done when" from the ticket's file in `tickets-to-import/`, if there is one, and asks for the rest: what changed, how it was checked, risk and undo. Then it shows the text, and asks before it sends anything.

| Command | For |
|---|---|
| `task pr -- --dry-run` | only show the text |
| `task pr -- --what "..." --checked "..." --risk "..."` | an agent, which cannot answer questions. Add `--why` if the ticket has no file. `--base`, `--title` and `--draft` work too |
| `task pr` again, after you pushed new commits | run the tests again, bring the version and the commits up to date, and clear the ticks of the review |
| `task pr:check -- <branch>` | the reviewer: work the version out again from what is on GitHub. It does not run the tests |
| `task pr:summary` | print only the parts "Version" and "Commits", to paste on the website |
| `task tag` | show which tag would come next. Only GitHub really makes it |

Text with double braces, such as `{{ x }}`, cannot go in an option. Answer the question instead.

**The title decides.** A squash makes one commit of the pull request, and only its title is left. `task pr` warns when a commit asks for more than the title does. With only one commit, GitHub can use the message of that commit instead, so the two have to ask for the same version.

### The test report

`task pr` runs the tests and writes the part "Tests", so nobody has to type or believe a number. `task test:report` prints only that part.

| In the report | Means |
|---|---|
| **Unit** | checks one thing, by itself. Every test without a marker counts as one |
| **Integration** | starts the server and asks it for a page. The author marks it with `@pytest.mark.integration`. It has nothing to do with the *environment* called integration |
| **New** | the branch that this goes into does not have this test yet |
| **Coverage** | how many lines of code in `app/` ran during the tests |

**Coverage says what was not tested, not that the rest is right.** A line counts as soon as it runs, even if no test looks at the result.

If a test fails, the pull request still opens, with a ❌. GitHub then runs the tests again on the branch combined with its target. That report is on the page of the check `test`, under "Summary".

## After the merge

**Tidy up** your own computer after you have merged pull requests:

```bash
git switch main && git pull
# shows which local branches and worktrees are done with, and why it keeps the others
task git:prune
# removes them
task git:prune YES=1
```

This leaves the branches on GitHub alone. `task pr:auto-delete:on` lets GitHub delete a branch after its pull request is merged, and `task pr:auto-delete:off` stops that. Two warnings:

- **Leave it off in the walkthrough**, which deletes its branches itself.
- **It deletes any branch that a pull request comes from, also `dev`.** So never open a pull request from `dev` itself while this is on.

## What stops a wrong number

| What | Stops it? |
|---|---|
| the warning in the description, `task pr:check`, and the reviewer | no: someone has to look |
| the check `version` on GitHub: is the title a good commit message, and does `VERSION` agree with the commits? | only if GitHub requires the check, which needs a public repo or a [paid plan](setup.md#what-a-free-github-plan-can-do). Otherwise it is just red |
| semantic-release, after the merge | **yes**: no tag if the numbers differ |
