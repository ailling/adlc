# The walkthrough: watch a release happen

Play one release story for real, on GitHub, in a copy of your own. Two agents change the same line, QA rejects a candidate, 1.3.0 goes live, production breaks and needs a hotfix, and 1.4.0 brings the rest. You make the decisions. The reasons behind the rules are in the [guide](../guide/README.md).

## Play it

You need git, the GitHub CLI `gh`, Python, Node.js and Task ([install them](../guide/setup.md#1-install-the-tools)), and `gh` has to be [logged in](../guide/setup.md#2-log-in-to-github). Docker runs the environments, and [Claude Code](https://code.claude.com) plays the agents.

Then, in the folder `adlc`:

```bash
# makes your copy. Expect: 2 passed, and then what to do next. Is there an old copy? You choose: remove it, or keep it and go on
task walkthrough:new
```

Choose how to play. Both ways tell the same story, in the same 18 steps (0 to 17):

| | [With Claude](steps-with-claude.md) | [By hand](steps-by-hand.md) |
|---|---|---|
| Good for | a first time: see the process, make the decisions | learning the commands |
| You | type `/walkthrough` in Claude Code, read each report, reply `c` or `s` | type every command, in three terminals |
| The agents | build, review, test and prepare the release | none: you do it all |
| Pictures | Claude draws them | you draw them, with a command after every step |

Compare your result with the [expected results](expected-results.md). To see the tickets move along on a board, [set up Linear](linear.md) first; that is optional. To play again, [clear up first](steps-with-claude.md#clear-up-or-start-over).

## Where it happens

Everything is in one private GitHub repo, `adlc-walkthrough`, and one folder with the same name, next to `adlc`. The original `adlc` is not touched.

| Folder | Who works there |
|---|---|
| `adlc-walkthrough` | you, the human |
| `adlc-walkthrough/worktree-agent1` | Agent 1, in a *git worktree*: its own files and branch, the same history |
| `adlc-walkthrough/worktree-agent2` | Agent 2, the same |

Claude and the agents use your `gh` login. With [the token we recommend](../guide/setup.md#2-log-in-to-github) it cannot delete a repository. It can still merge, start deploys, and delete branches and tags.

## Where the checks run

On your own computer, which costs no GitHub minutes: `task walkthrough:new` sets that up. You can switch at any time, and the switch counts from the next push.

| Command, in the copy | Does |
|---|---|
| `task runner:walkthrough` | starts the runner, the program that does the jobs. Leave its terminal open |
| `task ci:runner` | shows where the checks run now |
| `task ci:runner:local` | uses your own computer. Made the copy with `-- github`? Then first `task setup:runner` |
| `task ci:runner:github` | uses GitHub's computers |

- **Start Docker too**, for the images and the [environments](../guide/pipeline.md#the-environments). They only stay up, so that you can open them, on your own computer.
- **While the runner is off, the checks wait.** Start it, or switch to GitHub and push again.
- **The first check of a new copy runs on GitHub**, because it starts before the switch.
- **The runner works in its own folder**, on what you pushed. It never touches the files you are editing.

More: [the checks on your own computer](../guide/pipeline.md#the-checks-on-your-own-computer).

## The work log

Each run is recorded in one folder of the copy, `work-log/YYYY-MM-DD-NNN/`: the day it began, and a number. `task work-log` prints its path.

```text
work-log/2026-12-29-001/
  checklist.md          every step, version, image and deploy                         Claude
  notes.md              decisions, surprises and questions, with date and time        Claude, and you
  commands-by-hand.txt  every command you typed, with time, folder and exit code      your terminals
  step-03/
    commands.txt        the commands of this step                                     Claude
    output.txt          what they printed                                             Claude
    engineer.md, reviewer.md, qa.md, release-manager.md   the agents' reports          Claude
    report.md           the report of this step (only when you play step by step)     Claude
    story.png, git-graph.png   the pictures                                           task diagram
```

- **Never type a password or a token as part of a command** in these terminals: the log keeps what you type, and goes to GitHub at the end, in one commit on `dev`. Until then `git status` shows `?? work-log/`, and that is fine.
- **Playing by hand, the log has your commands, not what they print.** To keep that too, run `script -a "$(task work-log)/terminal.txt"` after step 0, and then `eval "$(task setup:terminal)"` again. `exit` ends it.
- **Lines that you paste in one go are one entry**, with the exit code of the last one. So look for a failure in the middle on your screen.

## Pictures

After each step, `task diagram -- <step>` in `adlc-walkthrough` draws all commits so far, and saves two pictures in the work log:

| File | Shows |
|---|---|
| `story.png` | left to right: what is new, pull requests and rebased commits, where each agent is, what runs where |
| `git-graph.png` | top to bottom, newest first: the three folders as git sees them, with every commit message |

The second one needs [git-graph](https://github.com/mlange-42/git-graph). Without it you only get the first.

```bash
brew install git-graph
```

Without Homebrew, [download it](https://github.com/mlange-42/git-graph/releases) and put `git-graph` in a folder on your `PATH`.
