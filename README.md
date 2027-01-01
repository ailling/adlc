# adlc: release engineering for an agentic-driven SDLC

This repo shows how people and agents can build and release software side by side, in one software development lifecycle (SDLC). You settle who decides what, and where work has to wait for a yes, before you start: then agents move fast, and nothing goes live without a decision.

![The road to production in six stops: ticket branch, integration, QA, UAT, change request and production. Each stop asks one question, and one named role decides.](guide/pictures/road-to-production.png)

The app is a single text file, so all attention goes to the process. Play the story in a private copy of your own, then take what you need.

## What you get

- **Roles and agents.** An engineer, a reviewer, a QA and a release manager agent do the work and advise. [A person decides](guide/agents.md).
- **Versions from commits.** The commit messages decide the next [version](guide/versioning.md), and a tool makes the tag.
- **CI on every pull request.** Tests, linters and a version check, [on GitHub's computers or on yours](guide/pipeline.md).
- **One image per release.** The [Docker image](guide/pipeline.md#the-docker-image) that was tested is the one that ships.
- **Four environments.** Integration, QA, UAT (where users say whether it is what they need) and production, each with a health check and a [way back](guide/rolling-back.md).
- **A board that follows the release.** Optional: tickets in [Linear](walkthrough/linear.md) move when their version is deployed.
- **Gates.** Places where work waits for a person. Optional: GitHub [refuses a deploy](guide/maturity-stages.md#stage-10-human-gates) that nobody approved.

## Where it stands

Everything up to the board in Linear works, and the whole story has been played from start to end on GitHub: 18 steps, 3 releases, 17 healthy deploys. The enforced gates are built, but not yet proven in a whole run. Jira is not started. See [the stages](guide/maturity-stages.md).

## Quick start

You need a GitHub account, git, the GitHub CLI (`gh`, logged in), Python 3.12+, Node.js 22.14+, Task, Docker and [Claude Code](https://code.claude.com/docs/en/setup). [Set up](guide/setup.md) has the commands to install them, and the token to log in with.

**1. Make your copy.**

```bash
gh repo clone ailling/adlc
cd adlc
task setup
# makes the private repo adlc-walkthrough in your account, and a folder next to this one. Expect: 2 passed
task walkthrough:new
```

**2. Start the runner**, the program that does GitHub's jobs on your computer. Start Docker, open a second terminal in the folder `adlc`, and leave this running:

```bash
cd ../adlc-walkthrough
# expect: Listening for Jobs
task runner:walkthrough
```

**3. Play the story**, in the first terminal:

```bash
cd ../adlc-walkthrough
claude
```

Say yes when it asks whether you trust the folder: the limits of the agents need that. Then type this. Claude explains each step, runs it, and waits for you:

```text
/walkthrough
```

Reply `c` to go on, which also approves the next decision, or `s` to stop. To play it again, first [clear up](walkthrough/steps-with-claude.md#clear-up-or-start-over).

## I want to

| I want to | Go to |
|---|---|
| install the tools, or try only the app | [Set up](guide/setup.md) |
| see a release happen, with Claude or by hand | [The walkthrough](walkthrough/README.md) |
| understand the process and its rules | [The guide](guide/README.md) |
| know what happens after a push | [From a push to a running version](guide/pipeline.md) |
| know what works on a free GitHub plan | [What a free GitHub plan can do](guide/setup.md#what-a-free-github-plan-can-do) |

## What is where

| Path | What |
|---|---|
| `guide/` | why it works this way, one page per subject |
| `walkthrough/` | the story, step by step |
| `app/` | the app, its tests and its `Dockerfile`. [What the icons mean](guide/setup.md#5-try-it) |
| `VERSION` | the version this branch is building |
| `Taskfile.yml`, `tasks/` | the commands you type. `task --list` shows them all |
| `.github/` | what GitHub does by itself (`workflows/ci.yml`), and the template for pull requests |
| `CLAUDE.md`, `.claude/` | the rules for Claude, its agents, and commands such as `/walkthrough` |
| `tickets-to-import/` | the five tickets of the story, for Linear |
| `work-log/` | in your copy: [what happened](walkthrough/README.md#the-work-log) in the walkthrough |

## License

Licensed under [MIT-0](LICENSE): use it for anything, no credit needed.
