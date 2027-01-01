# Branches and environments

A *branch* holds code. An *environment* is a place where one build runs, and it answers one question about that build. Read this page to see which question is asked where, who decides,
and what to do when releases overlap. How the environments run is in [the pipeline](pipeline.md#the-environments).

> **An environment answers a question. Only a decision or a merge changes the state.** Deploying a version never changes its number.

## The branches in one picture

The story of the [walkthrough](../walkthrough/README.md), from left to right. Each dot is a commit. The agents' own branches are left out.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"git0": "#2b3fd6", "git1": "#b87a14", "git2": "#b87a14", "git3": "#0f8f7a", "gitBranchLabel0": "#fff", "gitBranchLabel1": "#fff", "gitBranchLabel2": "#fff", "gitBranchLabel3": "#fff", "commitLabelColor": "#111", "commitLabelBackground": "#f1f1f4", "tagLabelColor": "#111", "tagLabelBackground": "#ffe9c7", "tagLabelBorder": "#b87a14", "commitLabelFontSize": "12px", "tagLabelFontSize": "13px"}}}%%
gitGraph
    commit id: "start" tag: "v1.2.4"
    branch dev order: 3
    commit id: "null fix: 1.2.5-dev.1"
    commit id: "CSV export: 1.3.0-dev.1"
    branch release/1.3.0 order: 1
    commit id: "1.3.0-rc.1"
    commit id: "1.3.0-rc.2"
    checkout dev
    merge release/1.3.0 id: "comma fix: 1.3.0-dev.2"
    checkout main
    merge release/1.3.0 id: "release 1.3.0" tag: "v1.3.0"
    checkout dev
    merge main id: "merged back"
    commit id: "Excel export: 1.4.0-dev.1"
    checkout main
    commit id: "hotfix" tag: "v1.3.1"
    checkout dev
    merge main id: "hotfix: 1.4.0-dev.2"
    branch release/1.4.0 order: 2
    commit id: "1.4.0-rc.1"
    checkout main
    merge release/1.4.0 id: "release 1.4.0" tag: "v1.4.0"
    checkout dev
    merge main id: "merged back again"
```

- **A feature** goes into `dev`, and reaches `main` only by way of a release branch.
- **A hotfix** goes straight into `main`. The Excel export, which is not ready, stays on `dev` and ships later as 1.4.0.
- **Every fix comes back to `dev`.** Otherwise the bug returns in the next release.

The picture gives the first candidate of a release a dot of its own, to show the cut. In git it is the same commit as the last build of `dev`.

## A normal release

QA looks for bugs. UAT (user acceptance testing) asks whether this is what users need. A *candidate*, such as `1.3.0-rc.1`, is a build that may become the release.

| Version | Where it is | The question | Who decides | If yes |
|---|---|---|---|---|
| none yet | feature branch | does this change work by itself? | reviewer | merge into `dev`: `1.3.0-dev.1` |
| `1.3.0-dev.1` | integration | does everything work together, and is it worth releasing? | release manager | cut `release/1.3.0`: `1.3.0-rc.1` |
| `1.3.0-rc.1`, then `rc.2` | QA | is it free of bugs that matter? | QA lead | cleared: the same candidate goes to UAT |
| `1.3.0-rc.2` | UAT | is this what users need? | UAT reviewer | signed off, on the change request |
| `1.3.0-rc.2` | change request | may it go live now? | CR approver | merge into `main`, tag and deploy: `1.3.0` |
| `1.3.0` | production | is it healthy with real users? | whoever is on call | it stays. If not, [roll back](rolling-back.md) |

If QA finds a bug, fix it on the release branch, bring the fix into `dev`, and give QA the new candidate. After the release, merge `main` back into `dev`.

## A hotfix

A hotfix skips the release branch and the full round in QA, but not the approval:

1. Branch from `main`, fix it, have it reviewed, and merge into `main`. The tag is `1.3.1`.
2. UAT checks: is it fixed, and did nothing else come along?
3. A person approves a fast-track change request, and it goes live.
4. Merge `main` back into `dev`.

Here the version has its final number *before* UAT. So a number without `-rc` does not prove that anyone accepted it. The change request does.

## What turns a candidate into a release?

**The approved change request, carried out by the merge into `main` and the tag.** UAT says "this is good". The change request says "ship it, now". A signed-off candidate can still
wait for a quieter day, or never ship.

**Why does UAT come before the merge?** So that `main` never holds a version that nobody accepted.

**Why does the sign-off still count after the merge?** Because the files are the same. Check it. This must print nothing:

```bash
git diff v1.3.0-rc.2 v1.3.0
```

If it prints something, for example because a hotfix reached `main` in between, UAT approved something else. Bring `main` into the release branch, make a new candidate, and test that.

## What runs in UAT?

The version that was last deployed to it: a candidate that QA cleared, or a hotfix from `main`. In the walkthrough that is 1.2.4, then 1.3.0-rc.2, then 1.3.1, then 1.4.0-rc.1.

**A sign-off names one exact version**, so a new candidate starts without any. Clearing and signing off are comments on the change request, and normally nothing enforces them. With
`/walkthrough all-gated`, GitHub refuses a deploy to UAT or production that nobody approved: see [stage 10](maturity-stages.md#stage-10-human-gates).

## Several releases at once

**Keep one UAT, and one open release at a time.** Releases build on each other: 1.4.0 contains 1.3.0, so if 1.3.0 changes, what you tested as 1.4.0 is out of date. More
environments do not solve that. The [version tags](pipeline.md#the-checks-and-the-tags) also stop on every branch while there are two release branches.

- **Release smaller and more often**, so that UAT takes hours or a day.
- **Keep working on `dev`.** Only the next *cut* has to wait.
- **If a queue stays**, put the waiting work in one release, or switch unfinished parts off with a feature flag.

**A hotfix while a release is in UAT** goes first, because production is broken:

1. It takes over UAT for its quick check, and goes live.
2. Merge `main` back into `dev` **and into the open release branch**. Expect a conflict in `VERSION`: [keep the higher number, and check it](versioning.md).
3. The release gets a new candidate. QA and UAT look again, mainly at what changed.

**An environment per release?** Start with one fixed UAT. It has one address, so nobody tests the wrong version, and there is only one to fill with data and accounts. Add a second,
temporary one if hotfixes often interrupt UAT.
