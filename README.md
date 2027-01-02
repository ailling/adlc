# Effective Release Engineering for Agentic-Enabled SDLC

This repository establishes a release process where agents do most of the work and people are making the decisions, with every change tied to a reason. It's the companion to a series of articles. Use it as a reference, as a teaching aid, or as a template for your own project.

Getting a coding agent to write code is easy. Adopting agents *effectively* is harder, because people need to follow, trust and ship the work. Without an agreed process, teams either merge whatever seems to work and keep prompting on top of it, or the work sits on hold because it's impossible to review. The work may be good, but if it never ships, the money and agent hours are wasted.

Skilled software developers learn this process on the job and incorporate it into their day-to-day language and meetings rather than writing it down. But agents rely on explicit documentation, and without it they guess. Agentic development requires making the implicit explicit: what an agent may do alone, what requires a person's approval, and when an agent must stop and ask.

Don't disengage, double down: invest in effective standards and rules of the road that allow agents and humans to work together. Agents can then move quickly between decisions, and nothing goes live without one.

## Read the Articles and Follow Along

- [Part 1](https://alanilling.com/effective-release-engineering-for-agentic-enabled-sdlc-part-1-c821d2f87870) covers the core components, from decision rights and commits to releases and environments, and an order to phase them in.
- [Walkthrough](https://medium.com/p/2861d6993739) puts those components into practice with this repository, taking a small application through two releases and a hotfix.

## Demonstration of an Effective Agentic Development Lifecycle

To keep this concrete, the example follows a small Application Team releasing two features and fixing bugs along the way. Two agents start at the same time and generate a merge conflict, QA rejects a release candidate, and a bug that is losing data in production must be prioritized over a feature that is still waiting to be tested.

The application itself is fake, and contains no feature code. It only serves a text file that represents the backlog, with one line per ticket. "Feature development" and "bug fixes" mean changing the lines in that text file. This keeps the focus on the release process, which runs for real, with pull requests, checks, tags, images and deployments on your own GitHub account and computer.

These are the components from the articles, and where to find each one:

| Component | Purpose | In This Repository |
|:---|:---|:---|
| Decision rights | Define who may approve what, agreed on before the work starts | [Who does what](guide/who-does-what.md) |
| Agents with defined roles | Give the engineer, reviewer, QA and release manager agents their own instructions and limits | [The agents](guide/agents.md) |
| Conventional Commits | Tie every change to its type and its ticket, readable by both people and tools | [Commit messages](guide/commit-messages.md) |
| Semantic versioning | Determine the next version from the commits, and create the tags with a tool | [Versioning](guide/versioning.md) |
| Branches and environments | Separate new work, what is being tested, and what is live | [Branches and environments](guide/environments.md) |
| CI and Docker images | Run the same checks on every pull request, and ship exactly what was tested | [From a push to a running version](guide/pipeline.md) |
| Rollback | Return production to the previous version when a release isn't healthy | [Rolling back a release](guide/rolling-back.md) |
| Project tracking (optional) | Show where each ticket is on its way to production | [Set up Linear](walkthrough/linear.md) |

The repository uses GitHub and Claude Code. The core concepts apply regardless of your particular toolstack.

## Initial Setup

Start by [installing the tools](guide/setup.md#1-install-the-tools): git, the GitHub CLI, Python, Node.js, Task, Docker and Claude Code. Then clone this repository, log in to GitHub, install the dependencies, and verify that everything works:

```bash
git clone https://github.com/ailling/adlc.git
cd adlc
# asks for your GitHub token and logs in. Expect: Logged in to github.com
task setup:env
# installs the Python and Node.js dependencies
task setup
# expect: 2 passed
task test
```

`task setup:env` displays the link to create [the token](guide/setup.md#2-log-in-to-github), and stores it in `.env`, which git ignores. It also asks for a second token, which is optional and allows `task walkthrough:remove` to delete your walkthrough copy on GitHub when you're done with it.

To use project tracking, [set up Linear](walkthrough/linear.md) at this point. It's optional, and allows the tickets of the example to move across a board as their versions are deployed.

Then create your own copy to run the walkthrough in:

```bash
task walkthrough:new
```

This uses the repository as a template to create `adlc-walkthrough`, a private repository in your GitHub account, with a folder of the same name next to this one. Everything from this point on happens in that copy, and the original isn't affected.

## Run the Walkthrough

The walkthrough has 18 steps, and they are the same whether you have Claude Code drive or run them by hand. Each guide continues from the setup above:

| Guide | Command | What Happens |
|:---|:---|:---|
| [With Claude Code](walkthrough/steps-with-claude.md) | `/walkthrough all` | Completely driven by Claude, from start to finish, in about an hour. You approve all the decisions in advance, and it only stops to ask if an agent advises against continuing |
| [With Claude Code](walkthrough/steps-with-claude.md) | `/walkthrough` | One step at a time. Claude explains the step, runs it, reports and waits for your decision |
| [By hand](walkthrough/steps-by-hand.md) | You type each one | You learn what every command does, and take on all the roles yourself |

If you're new to this process, have Claude drive first and then run through it by hand.

## Use It for Your Own Project

The same template works for your own application. [Make your own copy](guide/setup.md#3-make-your-own-copy) explains how to create a repository from it under a different name. Phase in the components over time, and course-correct based on what's working and what isn't for your team.

## License

Licensed under [MIT-0](LICENSE). Use it for anything, no credit needed.
