# The guide: why we release this way

This guide explains release engineering that lets people and agents work side by side. Read it to learn who does what, who decides, and why. To see it happen, play the [walkthrough](../walkthrough/README.md).

## The goal

With agents, writing a change is quick. Deciding what is ready to ship is now the slow part. And an agent does not know the rules that nobody wrote down: it guesses, and quickly.

So we settle at the outset who may do what, who decides, and where work stops until somebody says yes. Then agents can go fast everywhere else, and nothing goes live without a decision.

This is about how a change moves. It does not make badly tested code better.

## The big picture

🤖 an agent does it · 👤 a person decides · grey: where the code is, with its version

```mermaid
flowchart TB
    subgraph one ["1. Build"]
        direction LR
        ticket["Ticket: what,<br>and when it<br>is done"] --> build["🤖 An agent builds<br>it on its own branch,<br>opens a pull request"]
        build --> review{"👤 Review:<br>good enough?"}
        review -- "no" --> build
        review -- "yes: merge" --> dev["<b>dev</b><br>all new work together<br>1.3.0-dev.1"]
    end
    subgraph two ["2. Test the candidate"]
        direction LR
        rc["<b>release/1.3.0</b><br>holds still<br>1.3.0-rc.1"] --> qa{"👤 QA:<br>any bugs?"}
        qa -- "yes" --> fix["🤖 An agent fixes it:<br>1.3.0-rc.2"]
        fix --> qa
        qa -- "no: cleared" --> uat{"👤 UAT:<br>what users<br>need?"}
    end
    subgraph three ["3. Go live"]
        direction LR
        cr{"👤 Change<br>request:<br>live now?"} -- "approved: merge" --> main["<b>main</b><br>what production runs<br>1.3.0"]
        main --> back["merged back<br>into <b>dev</b>"]
    end
    one -- "👤 worth releasing: cut the release" --> two
    two -- "signed off" --> three
    classDef agent fill:#d9f2ec,stroke:#0f8f7a,color:#111
    classDef person fill:#ffe9c7,stroke:#b87a14,color:#111
    classDef code fill:#f1f1f4,stroke:#77778a,color:#111
    classDef row fill:none,stroke:#77778a
    class one,two,three row
    class build,fix agent
    class review,qa,uat,cr person
    class ticket,dev,rc,main,back code
```

- A **release candidate**, such as `1.3.0-rc.1`, is a build that may become release 1.3.0. To **cut** a release is to split it off from `dev` to test it.
- In **QA**, testers look for bugs. In **UAT** (user acceptance testing), users say whether it is what they need.
- A **change request** asks for the formal "yes, now".

An urgent fix takes a shorter road: see [the branches in one picture](environments.md#the-branches-in-one-picture).

## The ideas

- **Tools do the arithmetic, agents do the work, people make the calls.** A fixed rule works out the version. An agent writes the change and its test. Someone has to answer for "ship it".
- **Changes meet on `dev` first, and `main` moves last.** Problems between two changes show up before a release is cut. `main` is what production runs, or is about to run.
- **Small and urgent goes first.** The bigger change solves the conflict on its own branch, and proves it with a test.
- **What was tested is what ships.** Production gets the same image that QA and UAT approved. Only its name changes.
- **A patch number is a promise.** 1.3.1 holds fixes only, never a new feature. An urgent fix starts from `main`, so unfinished work stays out.

The story behind them is in the slides: [PDF](deck/Release-process-story-v8.pdf), [PowerPoint](deck/Release-process-story-v8.pptx).

## How we work

1. **Ticket.** It says what is wanted and when it is done. Branches and commits use its id, such as `APP-1`. Real work has its ticket in Linear; the walkthrough also works without.
2. **Build.** An agent works on a branch named after the ticket, changes as little as possible, and opens a pull request with `task pr`.
3. **Checks.** GitHub runs the tests, `task lint` and `task pr:check`. You can run the same tasks before you push.
4. **Review and merge.** You read the change, check the version with `task pr:check -- <branch>`, and [merge](commit-messages.md#when-you-merge-on-github). Claude never merges your pull requests, except when you run `/walkthrough`.

Engineer, reviewer, QA and release manager each have a Claude agent: [the agents](agents.md).

## The rules

| Rule | Checked by | More |
|---|---|---|
| Every commit is `type(APP-n): what changed`, or `type: what changed` if it needs no ticket | `task lint`, also on GitHub | [commit messages](commit-messages.md) |
| The pull request that changes the version also changes `VERSION`. If the numbers differ, a person decides | `task pr:check`, and again before the tag | [versioning](versioning.md) |
| The author never reviews its own work | an agreement | [who reviews](who-does-what.md#who-reviews) |
| Nothing is merged while a check is red | you: [on a free plan](setup.md#what-a-free-github-plan-can-do) GitHub shows it, and does not stop you | [the checks](pipeline.md#the-checks-and-the-tags) |
| Nobody types a version tag | an agreement: GitHub makes them | [the tags](pipeline.md#the-checks-and-the-tags) |
| Nothing goes to UAT or production without a yes for that exact version | an agreement. With `/walkthrough all-gated`, GitHub refuses the deploy | [human gates](maturity-stages.md#stage-10-human-gates) |

## One page per subject

Start here:

1. [Set up](setup.md): install the tools, log in, and make your own copy.
2. [Who does what](who-does-what.md): what to automate, what to give an agent, what to decide yourself.
3. [The agents](agents.md): one per role, how to use them, and what they can and cannot do.
4. [Branches and environments](environments.md): the question that each one answers, and who decides.
5. [From a push to a running version](pipeline.md): the checks, the tags, the Docker image and the deploys.

Look up when you need it:

- [Commit messages](commit-messages.md): the format, and what checks it.
- [Versioning](versioning.md): who picks the number, and who checks it.
- [Rolling back a release](rolling-back.md): the command, when to use it, and what to do after it.
- ["We need the fix now, but not the feature"](shipping-only-a-fix.md): release one change without the rest.
- [GitHub Actions or GitLab CI?](github-actions-vs-gitlab-ci.md) A comparison.
- [The maturity stages](maturity-stages.md): what works now, and what comes next.
