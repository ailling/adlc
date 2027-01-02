# Set up Linear for the walkthrough (optional)

With [Linear](https://linear.app) connected, the five tickets of the story follow your pull requests and deploys across a board. You need it for [`/walkthrough all-gated`](steps-with-claude.md#play-it-with-decisions); the rest of the story works without it.

Do parts 1 to 4 once, before you make the copy. Part 5 is for every new copy.

| Part | What it gives you |
|---|---|
| [1. A team](#1-make-a-team) | a place for the five tickets, and their names, such as `APP-1` |
| [2. `LINEAR_TEAM_KEY`](#2-put-its-identifier-in-env) | the same names in your copy |
| [3. GitHub](#3-connect-github) | tickets that move when a pull request opens or merges |
| [4. `LINEAR_API_KEY` and the board](#4-an-api-key-and-the-board) | our columns and rules, and tickets that move at a deploy |
| [5. The tickets](#5-in-every-new-copy) | Claude logs in to Linear, and fills the team |

## Which plan you need

Free should be enough to play the story. We only ran it on Basic, and Linear does not say whether extra columns and rules per branch are on every plan.

| | Free | Basic |
|---|---|---|
| Price | $0 | $10 per user per month, billed yearly |
| Teams | 2 | 5 |
| Issues | 250 | unlimited |
| Integrations (such as GitHub), API and MCP | included | included |

From Linear's [pricing page](https://linear.app/pricing), read on 2026-12-31. Starting over needs room for one extra team, for a moment: on Free, that means at most one team now.

## 1. Make a team

Every ticket belongs to a team, and the team's *identifier* is the first part of its name. Our example is "Application Team", with the identifier `APP`. Choose any other you like.

1. In Linear, open **Settings**. Under **Your teams**, click the **+**.
2. Name: `Application Team`. Identifier: `APP`. Linear suggests one itself, so check it. You find it later in the settings of the team, under **General**.
3. **Leave the team empty**, and do not use one that ever had tickets. The story needs the numbers 1 to 5, and Linear never gives a number twice.

## 2. Put its identifier in `.env`

In the folder `adlc`, the original, make the file `.env` if it is not there: `task setup:env`. Add the lines for Linear yourself. These settings can be in it:

| Line | What for | Needed? |
|---|---|---|
| `LINEAR_TEAM_KEY=ENG` | the names of the tickets | only if your team's identifier is not `APP` |
| `LINEAR_API_KEY=lin_api_...` | [the board, and moving tickets at a deploy](#4-an-api-key-and-the-board) | yes |
| `GH_TOKEN=ghp_...` | [logging in to GitHub](../guide/setup.md#2-log-in-to-github) | no; `gh auth login` works too |
| `GH_DELETE_TOKEN=ghp_...` | [removing an old copy](../guide/setup.md#a-second-token-to-clear-up-optional) | no; without it you click |

`task walkthrough:new` puts your identifier everywhere in the new copy: the guides, the tickets, the commands and the rule for commit messages. So you can paste every command as it is. A copy that you already have keeps its names.

Git ignores `.env`, so it stays on your computer. Claude may not read it.

## 3. Connect GitHub

Linear then sees your pull requests, and finds the ticket by its name in the branch and the title.

**First check the name at the top left in Linear: is it the workspace with your team?** Nothing warns you if you connect the wrong one. A GitHub account can only be connected to [one workspace at a time](https://linear.app/docs/github). Does another one have it? Disconnect it there first, if nobody there needs it.

Use the browser, not the Linear app, because the login goes through GitHub and back.

1. In Linear: **Settings > Integrations > All integrations > [GitHub](https://linear.app/settings/integrations/github) > Enable**. Choose your GitHub account.
2. Choose which repos Linear may see:

   | Choice | Good | Less good |
   |---|---|---|
   | **All repositories** | a new copy is included by itself | Linear sees all your repos, and a pull request elsewhere with `APP-1` in its title could move the ticket |
   | **Only select repositories** | Linear sees nothing else | you add every new copy on GitHub: [Settings > Applications](https://github.com/settings/installations) > Linear > Configure |

3. Click **Install**, log in to GitHub if it asks, and wait until you are back in Linear.
4. **Check it:** open the same page again. Your GitHub account must be under **Connections**, with a green "Connected". If it says "No organizations connected", click **Enable** again.

Leave the other settings on that page like this:

| Setting | Our choice | Why |
|---|---|---|
| **Link commits to issues** | off | pull requests already link the ticket, and `fix(APP-3)` in a commit could make it "Done" too early |
| **GitHub issue sync** | no repository | the change requests of the story are GitHub issues, and would become tickets |
| **Code access** | not needed | it is only for reading and reviewing code in Linear |

## 4. An API key, and the board

By default, Linear calls a ticket "Done" after its first merge, long before users have it. Our board shows how far the *version* is:

| Column | A ticket is here when | Who moves it |
|---|---|---|
| Backlog, Todo | it is an idea, or clear enough to build | a person |
| **Needs you** | it is a decision that waits for your comment, in [`/walkthrough all-gated`](steps-with-claude.md#play-it-with-decisions) | Claude, and to Done after your answer |
| In Progress | a draft pull request is open | Linear |
| In Review | that pull request is ready for review | Linear |
| **On dev** | it is merged into `dev` | Linear |
| **In QA** | it is in a release candidate, or its fix is merged into the release branch | the deploy to QA; Linear for the fix |
| **In UAT** | users try that version, or its hotfix is merged into `main` | the deploy to UAT; Linear for the hotfix |
| Done | the version is live | the deploy to production |
| Canceled, Duplicate | it will not be built | a person |

First make a key, so that a task can set this up:

1. In Linear: **Settings > Account > [Security & Access](https://linear.app/settings/account/security)**, and create a personal API key.
2. Let it read, write and change the settings of the team. Do not limit it to one team if a task has to make a team, here or when you start over.
3. Put it in `.env`, in the folder `adlc`: `LINEAR_API_KEY=lin_api_...`

**The key is a password:** never put it in a chat or in a file that git keeps. `task walkthrough:new` gives it to the new repo as a *secret*, because GitHub's deploys need it. GitHub shows a secret to nobody, but whoever may change the workflows of that repo can use it.

Then, in the folder `adlc`:

```bash
# only look: what would change?
task setup:linear -- APP --dry-run
# do it: the columns, the rules, and a check that GitHub is connected. Running it again is safe
task setup:linear -- APP
# no team yet? With a name behind it, this makes the team too, instead of part 1
task setup:linear -- APP "Application Team"
```

It changes only that team, moves no ticket and removes no column. It does take away Linear's rule that every merge means "Done", so do not give it a team that does real work in another way. Without an identifier it takes `LINEAR_TEAM_KEY` from `.env`.

## 5. In every new copy

Make the copy with `task walkthrough:new`. Before step 0, start `claude` in `adlc-walkthrough`, and answer yes twice: you trust the folder, and you allow the server `linear`. Then type:

```text
/mcp                     choose linear, and log in with your browser. Look whether it is the right workspace
/import-tickets          in an empty team: makes APP-1 to APP-5
/import-tickets reset    only if you kept the old tickets: puts the same five back to Todo
```

Without Claude, make the tickets by hand, in the order of the files in [`tickets-to-import/`](../tickets-to-import). The first line is the title, and everything from `SUMMARY` on is the text.

## What to expect

Pull requests move the tickets up to "On dev", and after that the deploys do. A deploy finds its tickets in the commits since the last release, and moves them only forward. Its page on GitHub has a line for each: `tickets: APP-1 from In QA to In UAT`.

| After step | CSV export (`APP-1`) | Null values (`APP-3`) | Commas (`APP-5`) | Excel export (`APP-2`) | Late records (`APP-4`) |
|---|---|---|---|---|---|
| 1 | **In Progress** | Todo | Todo | Todo | Todo |
| 2 | In Progress | **In Progress** | Todo | Todo | Todo |
| 3 | In Progress | **On dev** | Todo | Todo | Todo |
| 5 | **On dev** | On dev | Todo | Todo | Todo |
| 6 | **In QA** | **In QA** | Todo | Todo | Todo |
| 7 | In QA | In QA | **In QA** | Todo | Todo |
| 8 | **In UAT** | **In UAT** | **In UAT** | Todo | Todo |
| 11 | **Done** | **Done** | **Done** | Todo | Todo |
| 12 | Done | Done | Done | **On dev** | Todo |
| 14 | Done | Done | Done | On dev | **In UAT** |
| 15 | Done | Done | Done | On dev | **Done** |
| 17 | Done | Done | Done | **Done** | Done |

- **A wrong column does not stop the story**, and the story does not check it.
- **`/walkthrough all-gated` adds eleven tickets**, one for each decision. They go from Needs you to Done.
- **After a [rollback](../guide/rolling-back.md) the tickets stay in Done**, although the version is not live any more. Move them back by hand.

## Start over in Linear

Do this before another run, as part of [clearing up](steps-with-claude.md#clear-up-or-start-over). It replaces the whole team, because the next ticket in the old one would be `APP-6`. In the folder `adlc`:

```bash
# only look: what would go?
task linear:reset -- APP --dry-run
# replace the team by an empty one: no tickets, and Linear's own board. It asks you to type APP
task linear:reset -- APP
# and give it our board again. Then, in the copy, /import-tickets
task setup:linear -- APP
```

- **What stays:** the connection with GitHub, your key, your other teams, and the name and identifier of this one.
- **It refuses** when the team holds a ticket or a project that is not of the walkthrough.
- **A mistake?** For 30 days you can restore the old team in Linear: **Settings > Teams > Recently deleted**.
- **If Linear refuses** because your plan has no room for another team, nothing has changed. If it refuses something later, the command says what is left and what you do.
- **Rather keep the team?** Skip this, and type `/import-tickets reset` in the next copy. The tickets keep their old comments and links.

## If something goes wrong

- **`/mcp` does not show `linear`**: Claude Code reads `.mcp.json` when it starts. Close it, and start it again in the folder of your copy.
- **`/import-tickets` finds no team**: it says which one it looked for. The identifier in Linear differs from the names in your copy, or you are logged in to another workspace.
- **`/import-tickets` says that a number is not right**: the team had tickets before. [Start over in Linear](#start-over-in-linear), and import again. If that refuses, make a new team with another identifier, put it in `.env`, and make a new copy.
- **A ticket does not move after a deploy**: look for the lines with `tickets:` on the page of that run on GitHub. "no secret LINEAR_API_KEY" means that the key was not in `.env` when you made the copy. In the copy, run `gh secret set LINEAR_API_KEY`, paste the key when it asks, and run that job again.
- **"gate: refused" at a deploy**: nobody approved that version for that environment, and this copy is played with gates. The line says which ticket to answer. To play on without gates, in the copy: `gh variable delete GATES`.
- **A ticket shows no pull request**: GitHub is not connected to this workspace, or Linear may not see the repo. Do the check in [Connect GitHub](#3-connect-github). After that, change the title or text of a pull request that is still open: then Linear looks at it again.
