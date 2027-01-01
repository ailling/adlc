#!/usr/bin/env bash
# Install or upgrade Task (go-task) to the latest release, using the install script from taskfile.dev.
# Same command for both: it always puts the latest release in ~/.local/bin/task. A Homebrew copy is not touched; if your shell would still run
# another copy, the script says so and exits with an error.
#
# This is a .sh file and not a task because `task` cannot run before it is installed.
#
# Usage: scripts/install-task.sh
set -euo pipefail

DIR="$HOME/.local/bin"

echo "before: $("$DIR/task" --version 2>/dev/null || echo "not installed") ($DIR/task)"

# download first, run second: if the download fails, the script stops here
installer="$(curl -fsSL https://taskfile.dev/install.sh)"
sh -c "$installer" -- -b "$DIR"

echo "after:  $("$DIR/task" --version) ($DIR/task)"

# which copy does your shell find first?
found="$(command -v task || true)"
if [ "$found" != "$DIR/task" ]; then
  echo
  echo "But 'task' in your shell is: ${found:-not found}"
  case "$found" in
    "") echo "Add this to ~/.zshrc (bash: ~/.bashrc): export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
    "$(brew --prefix 2>/dev/null || echo /opt/homebrew)"/*) echo "Remove the Homebrew copy: brew uninstall go-task" ;;
    *) echo "Remove that copy, or put $DIR before it in PATH." ;;
  esac
  echo "Then open a new terminal."
  exit 1
fi
