# From a push to a running version

This page explains what GitHub does after you push: it checks the change, tags the version, builds one Docker image and deploys it. Read it when a check is red, a tag is missing, or you want to deploy.

All of it is in one file, [`.github/workflows/ci.yml`](../.github/workflows/ci.yml). Each job prepares a computer and then runs a task. You can run the checks yourself too, before you push.

```mermaid
flowchart LR
    pr["A pull request<br>is opened or changed"] --> checks["⚙️ test<br>⚙️ lint<br>⚙️ version"]
    checks --> person{"👤 Reviewer:<br>merge?"}
    person -- "yes" --> push["A push to dev, main<br>or a release branch"]
    push --> again["⚙️ test<br>⚙️ lint"]
    again -- "pass" --> tag["⚙️ tag:<br>do the commits<br>and VERSION agree?"]
    tag -- "no" --> stop["👤 no tag:<br>a person looks"]
    tag -- "yes" --> image["⚙️ image:<br>built, or found"]
    image -- "dev or a<br>release branch" --> deploy["⚙️ deploy to<br>integration or QA"]
    image -- "main" --> ask["👤 a person asks<br>for the deploy"]
    classDef person fill:#ffe9c7,stroke:#b87a14,color:#111
    classDef tool fill:#e3e6fb,stroke:#4a55c4,color:#111
    classDef code fill:#f1f1f4,stroke:#77778a,color:#111
    class checks,again,tag,image,deploy tool
    class person,stop,ask person
    class pr,push code
```

## The checks and the tags

*CI* (continuous integration) runs the same checks for everybody, whoever wrote the change.

| Job | Runs | What it does |
|---|---|---|
| `test` | `task test:report`, `task test:scripts` | tests the branch, combined with its target |
| `lint` | `task lint` | checks the code and the commit messages |
| `version` | `task pr:check` | pull requests only: is the title a good commit message, and does `VERSION` agree with the commits? |
| `tag` | `task tag` | after a merge: makes `X.Y.Z-dev.N` on `dev`, `X.Y.Z-rc.N` on a release branch and `X.Y.Z` on `main`, each with a `v` in front |
| `image` | `task image:publish` | gives a tagged commit its [Docker image](#the-docker-image) |
| `deploy` | `task env:replace` | starts a version in an [environment](#the-environments), and checks it |

**Red means no.** On a [free plan](setup.md#what-a-free-github-plan-can-do) GitHub shows a red ❌ on a private repo, but you can still merge. Don't.

**Why test again after the merge?** Two pull requests can each pass and still not fit together.

**Is there no tag?** Look at the job `tag`:

- **Red:** read its log. Usually the commits and `VERSION` lead to different numbers, and a person decides [which one is wrong](versioning.md#who-does-what).
- **Green:** there was nothing to release, such as a merge with only `docs`. Or the branch had already moved on, and one tag covers both merges.
- **Skipped:** the tests or the linters failed, or this is the template `adlc` itself.

**Have one release branch at a time.** With two on GitHub, no branch gets tags any more, not even `main` for a hotfix. Delete a release branch when it has shipped.

## The checks on your own computer

The jobs run on GitHub's computers, or on yours. Yours costs no Actions minutes, and the [environments](#the-environments) stay up. `task walkthrough:new` sets this up for a walkthrough copy, so there you only start the runner.

> ⚠️ **Only for a private repo.** A job can do anything on your computer that you can. In a public repo, a stranger's pull request could start one. `task setup:runner` refuses a repo that is not private.

```bash
# once per repo: installs a runner, GitHub's program that waits for jobs and does them here
task setup:runner
# send the jobs to your computer, from the next push on
task ci:runner:local
# start the runner, and leave this terminal open. For the template itself: task runner:adlc
task runner:walkthrough
```

If your repo has another name, `task setup:runner` prints the command that starts its runner. `task ci:runner` shows where the jobs run now. `task ci:runner:github` sends them back to GitHub's computers.

- **While the runner is off, the jobs wait.**
- **A computer that sleeps stops its jobs.** The runner keeps yours awake with [`caffeinate`](https://ss64.com/mac/caffeinate.html), which comes with macOS, or [`systemd-inhibit`](https://man7.org/linux/man-pages/man1/systemd-inhibit.1.html), which comes with systemd on Linux. Both are optional: without them the runner works too, and it tells you to keep the computer awake yourself. Neither helps when you close the lid of a laptop.
- **Start Docker too.** The jobs `image` and `deploy` need it. The other tools are the ones you [installed](setup.md#1-install-the-tools).
- **The runner has a folder of its own**, next to the repo, such as `adlc-walkthrough-runner`. It tests what you pushed, not the files you are editing. It also holds a login for this computer, so never commit or share it.

To split the work, with short checks on GitHub and long tests on your computer, read the example [`ci-local.yml`](ci-local.yml).

## The Docker image

An *image* is the app with everything it needs to run, in one package. GitHub publishes one for every version tag on GHCR, its own place for images:

```text
ghcr.io/you/adlc-walkthrough:1.3.0-rc.2
```

```bash
# wait until the image of a tag is there, and show its name and digest
task wait:image -- v1.3.0-rc.2
# build the files in this folder and run them on http://localhost:8000
task image:run
```

**Build once, then only add names.** If you build again for production, you ship something that nobody tested.

![QA and UAT run 1.3.0-rc.2, and production runs 1.3.0. All three are the same Docker image, built once, with the same fingerprint.](pictures/one-image.png)

The merge into `main` makes a new commit, but its files are the same as those of the approved candidate. So the job looks at the *files*. If they have an image already, that image gets a second name. You can check it: the same *digest* (`sha256:...`, a fingerprint of the content) is the same image.

- **A version never moves to another image**, and there is no `latest`. You always name a version.
- **The images work on Intel and ARM**, and are private, like your repo.
- **A broken `Dockerfile` shows up only after the merge.** Run `task image:run` when you change it.

## The environments

An *environment* is a place where one version runs. Here each one is a container on your own computer. To *deploy* is to replace that container by one of another version; nothing is built.

| Environment | Open | Who starts the deploy |
|---|---|---|
| integration | http://localhost:8001 | GitHub, after every version on `dev` |
| QA | http://localhost:8002 | GitHub, after every version on a release branch |
| UAT | http://localhost:8003 | a person, after QA cleared the candidate. A hotfix: after its merge into `main` |
| production | http://localhost:8004 | a person, after the change request was approved |

```bash
task deploy -- uat 1.3.0-rc.2
task deploy -- production 1.3.0
# what runs where, and is it healthy?
task env:show
```

`task deploy` asks GitHub to run the job `deploy`, and waits for the result. So every deploy is in GitHub's list of runs, with who asked for it.

> ⚠️ **Nothing stops a wrong deploy**, such as a version that QA did not clear. Only `/walkthrough all-gated` makes GitHub [look for the approval](maturity-stages.md#stage-10-human-gates).

**Every deploy is checked.** The job asks three things: does `/health` say `ok`, does `/version` say the version you asked for, and does the page show the `backlog.txt` of that version? The last one is the proof, because `/version` only repeats what the deploy told it. If all is well, you see one line:

```text
deployed: uat 1.3.0-rc.2 http://localhost:8003 (health: ok, version: 1.3.0-rc.2, page: the backlog of v1.3.0-rc.2, before: 1.2.4)
```

If not, the version from before comes back, and the job is red. For a problem that shows up later, [roll back](rolling-back.md) yourself.

**On GitHub's computers a deploy is a rehearsal.** The version starts, is checked, and is gone when the job ends. To keep the environments up, use [your own computer](#the-checks-on-your-own-computer).

**To deploy somewhere else**, do two things:

1. Set the address, for example `gh variable set URL_QA --body https://qa.example.com`. The others are `URL_INTEGRATION`, `URL_UAT` and `URL_PRODUCTION`.
2. Add the command that starts a version there to `env:replace`, in [`tasks/env.yml`](../tasks/env.yml). Until then the deploy stops and says so.
