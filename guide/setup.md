# Set up: the tools, the login and your own copy

This page takes you from an empty computer to a copy that you can work in. You need it once, before the [walkthrough](../walkthrough/README.md) or before you use this process for work of your own. Do the steps in order.

## 1. Install the tools

You need a GitHub account and these tools:

| Tool | Why | Check |
|---|---|---|
| git | version control | `git --version` |
| GitHub CLI, `gh` | makes your copy, and talks to GitHub | `gh --version` |
| Python 3.12+ | runs the app and its tests | `python3 --version` |
| Node.js 22.14+ | runs the tools that check commit messages and make version tags | `node --version` |
| Task 3.x | short names for commands, such as `task test` | `task --version` |
| Docker with buildx | images and environments on your own computer. Not needed if [GitHub's computers](pipeline.md#the-checks-on-your-own-computer) do that work | `docker buildx version` |
| Claude Code | the agents. Not needed if you type every command yourself | `claude --version` |

**macOS**, with [Homebrew](https://brew.sh):

```bash
brew install git gh python@3.12 node go-task
```

**Linux**: Ubuntu 24.04 or Debian 13, or newer. Older ones have a Python that is too old.

```bash
sudo apt update
sudo apt install -y git curl python3 python3-venv
# gh, from GitHub's own package source: the one in Ubuntu and Debian can be old
sudo mkdir -p -m 755 /etc/apt/keyrings
curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null
sudo chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null
sudo apt update
sudo apt install -y gh
# Node.js, with nvm
curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh | bash
. "$HOME/.nvm/nvm.sh"
nvm install 24
# Task, into ~/.local/bin
sh -c "$(curl -fsSL https://taskfile.dev/install.sh)" -- -b "$HOME/.local/bin"
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
export PATH="$HOME/.local/bin:$PATH"
```

Another Linux: follow the instructions for [gh](https://github.com/cli/cli/blob/trunk/docs/install_linux.md), [Node.js](https://nodejs.org/en/download) and [Task](https://taskfile.dev/docs/installation), and take git and Python from your package manager.

**Both**: install [Docker](https://docs.docker.com/get-started/get-docker/) and [Claude Code](https://code.claude.com/docs/en/setup) from their own pages. Is git new on this computer? Then tell it who you are, because it puts this in every commit:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

To upgrade Task later: `brew upgrade go-task` on macOS, `scripts/install-task.sh` in this repo on Linux.

## 2. Log in to GitHub

`gh` needs a *token*: a password for programs, with limited rights. Claude and the agents use the same login, so give it one that cannot delete a repository.

**With one command.** `task setup:env` makes the file `.env`, shows the links that make your tokens, asks for the tokens, checks them, and logs in `gh`:

```bash
# no folder adlc yet? This needs no login
git clone https://github.com/ailling/adlc.git
cd adlc
# expect: Logged in to github.com
task setup:env
```

You do not see a token while you paste it. Press Enter to skip one. You can run this again at any time: it keeps what is there, and asks only for what is missing or what GitHub refuses. You can also type the tokens in `.env` yourself, and then run it for the login.

**The token.** [This link](https://github.com/settings/tokens/new?description=ADLC%20Walkthrough&scopes=repo,workflow,read:org,gist,read:packages) opens a new *classic* token with the right boxes ticked. Choose a short expiry date, and tick nothing else:

| Scope | Why |
|---|---|
| `repo` | make repos, push, and work with pull requests, issues and releases |
| `workflow` | change files in `.github/workflows` |
| `read:org` | not used here, but `gh` refuses a token without it |
| `gist` | not used here either; some ways of logging in ask for it |
| `read:packages` | see whether Docker images of an older copy are in the way |

Copy the token: GitHub shows it only once.

**Rather without `.env`?** Run `gh auth login`, and answer:

| Question | Answer |
|---|---|
| Where do you use GitHub? | GitHub.com |
| Preferred protocol for Git operations? | **SSH** if you have [a key on GitHub](https://github.com/settings/keys), otherwise HTTPS |
| Upload your SSH public key? (after SSH) | **Skip**: this token may not do that |
| Authenticate Git with your GitHub credentials? (after HTTPS) | Yes |
| How would you like to authenticate GitHub CLI? | **Paste an authentication token** |

**Check it:**

```bash
# expect: Logged in to github.com, a token that starts with ghp_, and the scopes 'gist', 'read:org', 'read:packages', 'repo', 'workflow'
gh auth status
```

Does the token start with `gho_`? Then `gh` still uses an older login through the browser. Run `task setup:env` or `gh auth login` again.

**Know what it can do.** This token can still merge, start deploys, and delete branches and tags, in every repo that you can write to. So it saves you from the worst mistake, not from all of them. With SSH, `git push` uses your key, and the scopes do not limit that.

**Keep it safe.** `.env` is the only file for this token: git ignores it, and Claude may not read it. Never put the token in another file or in a chat. `gh` keeps its login in the password store of your computer, or in a plain text file on a Linux without one: `gh auth status` shows where. To change its rights, or replace a lost one, click its name on https://github.com/settings/tokens.

### A second token, to clear up (optional)

To play the walkthrough again from the start, the old copy has to go: a repo and its Docker images. With a second token, `task walkthrough:new` and `task walkthrough:remove` delete them for you. Without it they tell you what to click, and wait.

1. Open [this link](https://github.com/settings/tokens/new?description=ADLC%20clear%20up&scopes=delete_repo,delete:packages,read:packages). It ticks `delete_repo`, `delete:packages` and `read:packages`, and nothing else. Choose a short expiry date.
2. Run `task setup:env` in the folder `adlc`, and paste it when it asks for `GH_DELETE_TOKEN`. Do not log in with this token, and do not give these rights to the first one.

Those two tasks only delete your copy `adlc-walkthrough`, and only after you type that name in a terminal. **The token itself can delete every repo of yours**, so keep it as safe as a password.

## 3. Make your own copy

This repo is a *template*: GitHub copies its files into a new private repo of yours, with a history of its own.

**To play the walkthrough**, run this in the folder where you keep your projects:

```bash
# skip the first line if you have the folder adlc already
git clone https://github.com/ailling/adlc.git
cd adlc
task setup
# expect: 2 passed, and then what to do next
task walkthrough:new
```

This makes the repo `adlc-walkthrough` and a folder with that name next to `adlc`, sets it up, and lets your own computer run its checks. For GitHub's computers, use `task walkthrough:new -- github`. Is there an old copy? Then you choose: type its name to remove it, or press Enter to keep it and go on. So you can also run this again when it stopped halfway.

**For work of your own**, make a copy with another name, because the walkthrough tasks delete `adlc-walkthrough`:

```bash
# in the folder where you keep your projects, not inside another repo
gh repo create my-project --template ailling/adlc --private --clone
cd my-project
# a template does not bring tags, and the next version is counted from this one
git tag "v$(cat VERSION)"
git push origin "v$(cat VERSION)"
# new work comes together on dev
git switch -c dev
git push -u origin dev
```

- **Your tickets have another prefix than `APP`?** Change it in `commitlint.config.js` and `scripts/pull_request.py`, or `task lint` refuses your `feat` and `fix` commits.
- **The jobs run on GitHub's computers.** To use yours: [the checks on your own computer](pipeline.md#the-checks-on-your-own-computer).

**To improve `adlc` itself**, fork it. Then run `gh repo set-default <your-name>/adlc` once, or `gh` can open your pull requests on the original.

## 4. Set up the repo

Run this once in every clone, in the root of the repo. `task walkthrough:new` has already done it in the copy it made.

```bash
task setup
```

It puts the Python tools in `.venv` and the Node.js tools in `node_modules`. Git ignores both, and the tasks find them, so there is nothing to activate. Run it again to upgrade the Python tools. To start over, delete `.venv` first.

## 5. Try it

```bash
# expect: 2 passed
task test
# shows app/backlog.txt on http://localhost:8000; Ctrl+C stops it
task run
```

While it runs, add a line to `app/backlog.txt`, such as `💡 Audit log is an idea (APP-6).`, save, and refresh the browser. Here, **changing that file is "building a feature"**.

The app has two more pages, which every deploy checks: `/health` says `ok`, and `/version` says the version, or `unknown` if no deploy started it. `task image:run` runs the same app as a Docker image.

The icon at the start of a line says where the item stands:

| Icon | Means |
|---|---|
| 💡 | idea: not built |
| 🐛 | bug: reported, not fixed |
| 🔥 | bug that hurts users in production now |
| ✅ | done: built or fixed, and covered by a test that passes |

A ✅ counts for the branch you see it on. Whether users have it depends on the version that runs in production.

## What a free GitHub plan can do

Everything here works on GitHub Free, in a private repo. But Free does not *enforce* every rule there: it shows a red check, and you have to respect it.

| | Free, private | Pro, private | Free, public | What we do on Free, private |
|---|---|---|---|---|
| Run the checks | ✅ about 2,000 minutes a month | ✅ about 3,000 | ✅ no limit | a whole walkthrough takes a small part of that |
| **Refuse a merge while a check is red** | ❌ | ✅ | ✅ | you see the ❌, and do not merge |
| Refuse a merge without a review | ❌ | ✅ | ✅ | agree that the author never reviews |
| Secrets per environment, and which branch may deploy to it | ❌ | ✅ | ✅ | secrets for the whole repo |
| Wait for a person's approval before a deploy | ❌ | ❌ | ✅ | the deploy itself looks for a yes in Linear: [human gates](maturity-stages.md#stage-10-human-gates) |
| Keep Docker images on GitHub | ✅ free for now | ✅ | ✅ | |
| Run jobs on your own computer | ✅ uses no minutes | ✅ | possible, but unsafe: a stranger's pull request could run code there | `task setup:runner` refuses a repo that is not private |

When the minutes are used up, GitHub starts no jobs on its own computers until the next month, unless you gave it a way to pay.

Plans change. GitHub's own pages: [plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans), [Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [packages](https://docs.github.com/en/billing/concepts/product-billing/github-packages), [environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments).
