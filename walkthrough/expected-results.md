# What to expect after the walkthrough

Compare your own run with this page after step 17. Only the commit hashes and dates differ from run to run.

> **In one sentence:** production runs 1.4.0, all four lines of the backlog are done there, and `dev` has nothing that production does not have.

## What runs where

| Integration | QA | UAT | Production |
|---|---|---|---|
| `1.4.0-dev.2` | `1.4.0-rc.1` | `1.4.0-rc.1` | `1.4.0` |
| http://localhost:8001 | http://localhost:8002 | http://localhost:8003 | http://localhost:8004 |

`task env:show` prints the same, with `health: ok` on every line. If the jobs ran on GitHub's computers, nothing keeps running and it shows nothing.

There were seventeen deploys, all healthy. GitHub started nine by itself, and a person asked for eight:

| Step | Integration | QA | UAT | Production |
|---|---|---|---|---|
| 0 | `1.2.4` | | `1.2.4`, asked | `1.2.4`, asked |
| 3 | `1.2.5-dev.1` | | | |
| 5 | `1.3.0-dev.1` | | | |
| 6 | | `1.3.0-rc.1` | | |
| 7 | `1.3.0-dev.2` | `1.3.0-rc.2` | | |
| 8 | | | `1.3.0-rc.2`, asked | |
| 11 | | | | `1.3.0`, asked |
| 12 | `1.4.0-dev.1` | | | |
| 14 | | | `1.3.1`, asked | |
| 15 | | | | `1.3.1`, asked |
| 16 | `1.4.0-dev.2` | | | |
| 17 | | `1.4.0-rc.1` | `1.4.0-rc.1`, asked | `1.4.0`, asked |

## The app: `app/backlog.txt`

| At the start (`v1.2.4`) | After the hotfix (`v1.3.1`) | At the end (`v1.4.0`), on `main` and on `dev` |
|---|---|---|
| 💡 CSV export is an idea | ✅ works, and values with commas are quoted | the same |
| 💡 Excel export is an idea | 💡 **still an idea** | ✅ **works** |
| 🐛 Null values show up as 'None' in reports | ✅ show as n/a in reports and exports | the same |
| 🔥 Late records are dropped on ingest | ✅ are kept on ingest | the same |

`task test` passes 8 tests on both, against 2 at the start.

## The versions, and their images

There are twelve version tags, and seven images. The same letter is the same image, with the same digest (`sha256:...`), the fingerprint of its content. Step 0 makes the first tag, and GitHub the other eleven.

| Step | Tag | On | Why this number | Image |
|---|---|---|---|---|
| 0 | `v1.2.4` | `main`, `dev` | the start | A |
| 3 | `v1.2.5-dev.1` | `dev` | a `fix`: PATCH | B |
| 5 | `v1.3.0-dev.1` | `dev` | a `feat`: MINOR | C |
| 6 | `v1.3.0-rc.1` | `release/1.3.0` | the same commit, now a candidate | C |
| 7 | `v1.3.0-rc.2` | `release/1.3.0` | the comma fix | D |
| 7 | `v1.3.0-dev.2` | `dev` | the comma fix, merged into `dev` | D |
| 10 | `v1.3.0` | `main` | the release | **D: what UAT signed off** |
| 12 | `v1.4.0-dev.1` | `dev` | a `feat` since 1.3.0: MINOR | E |
| 14 | `v1.3.1` | `main` | a `fix` since 1.3.0: PATCH | F |
| 16 | `v1.4.0-dev.2` | `dev` | the hotfix, merged into `dev` | G |
| 17 | `v1.4.0-rc.1` | `release/1.4.0` | the same commit, now a candidate | G |
| 17 | `v1.4.0` | `main` | the release | **G: what UAT signed off** |

On GitHub, an image has the name of its tag without the `v`, such as `1.3.0-rc.2`, and a second name that starts with `files-` ([why](../guide/pipeline.md#the-docker-image)).

**Two tags are missing, and that is right:** there is no `v1.2.5`, because the null fix went out as part of 1.3.0. The last merge into `dev`, after 1.4.0, has no tag, because it brings nothing new.

## On GitHub

| What | Expect |
|---|---|
| Branches | only `main` and `dev` |
| Pull requests | seven, all merged: #1 CSV export, #2 null fix, #4 comma fix, #5 release 1.3.0, #6 Excel export, #7 hotfix, #10 release 1.4.0 |
| Issues | three, all closed: #3, #8 and #9, the change requests for 1.3.0, 1.3.1 and 1.4.0 |
| Releases | `v1.3.0`, `v1.3.1`, and `v1.4.0` as the latest |
| Actions | every run green, except runs that GitHub canceled because a newer push came |
| Packages, on the right of the repo's page | `adlc-walkthrough`, private, with the twelve versions above, seven names that start with `files-`, and perhaps entries without a name: the parts for Intel and ARM |

Issues and pull requests share one count, so your numbers differ if you opened one yourself.

The boxes under "Review" in the pull requests stay empty: nothing ticks them yet.

**If Claude played the story**, the advice of the agents is in comments that begin with 🤖. Five pull requests have one of the reviewer: all but the releases, #5 and #10. Change request #3 has two of QA and two of the release manager, and #9 has one of each.

**With `/walkthrough all-gated`** there are also eleven decision tickets in Linear, and one red run: the deploy of `1.3.0-rc.1` to UAT, which GitHub refused on purpose. If you answered B to a question, that line of `backlog.txt` reads differently.

## On your computer

- `adlc-walkthrough` is on `dev`, and has the same commits as GitHub.
- `worktree-agent1` is still on `feat/APP-2-excel-export`, and `worktree-agent2` on `hotfix/APP-4-late-records`. Those branches are gone on GitHub, and stay here until you delete them.
- `work-log/` has a folder for this run, such as `2026-12-29-001`, and in it one for each step, with the pictures.

## One more commit: the work log

The story ends with a commit on `dev` that holds the [work log](README.md#the-work-log). It is a `docs` commit, so it gets no tag and no image. From then on `main` and `dev` differ in those files only. If you play by hand, you make this commit yourself, and there is no `checklist.md`.

## Check it yourself

In `adlc-walkthrough`:

```bash
git fetch --prune --tags origin
# expect: main and dev, and the twelve tags
git ls-remote --heads --tags origin
# expect: only the files in work-log/
git diff --stat origin/main origin/dev
# expect: no output, so production got exactly the files that UAT signed off
git diff v1.3.0-rc.2 v1.3.0
# expect: one digest, three times: production got the very image that UAT signed off
for v in v1.3.0-rc.2 v1.3.0-dev.2 v1.3.0; do task wait:image -- $v; done
# the same for 1.4.0: first no output, then one digest, three times
git diff v1.4.0-rc.1 v1.4.0
for v in v1.4.0-dev.2 v1.4.0-rc.1 v1.4.0; do task wait:image -- $v; done
# expect: the four versions above, health: ok, and nowhere WRONG
task env:show
# expect: seven merged, three closed, three releases
gh pr list --state all
gh issue list --state all
gh release list
```

Do you see something else? See [If something goes wrong](steps-by-hand.md#if-something-goes-wrong). If you stopped halfway, compare with "Running now" at the end of your last step.
