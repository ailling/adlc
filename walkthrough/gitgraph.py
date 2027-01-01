"""Draw the same commits as diagram.py with git-graph (https://github.com/mlange-42/git-graph):
step-03/git-graph.png in the work log of this run.

`task diagram -- 3` runs this after diagram.py. git-graph can look at one repo only, so this makes a temporary one
with the branches of all three folders: main, dev and release/* from GitHub, and the agents' own as agent1/... and
agent2/.... Without git-graph it only says how to install it.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# which branch a commit belongs to (first match wins), the lanes from left to right, and the colors of diagram.py
LANES = ["^main$", "^dev$", "^release/.*$", "^agent2/.*$", "^agent1/.*$"]
MODEL = f"""
persistence = {LANES}
order = ['^main$', '^release/.*$', '^dev$', '^agent2/.*$', '^agent1/.*$']
[terminal_colors]
matches = []
unknown = ['white']
[svg_colors]
matches = [['^main$', ['#2B3FD6']], ['^release/.*$', ['#B8791A']], ['^dev$', ['#3A3F55']],
           ['^agent2/.*$', ['#7B3FA8']], ['^agent1/.*$', ['#12907F']]]
unknown = ['#B8791A']  # the release line, once its branch is deleted
"""


def run(*command, **more):
    return subprocess.run([str(c) for c in command], check=True, capture_output=True, text=True, **more).stdout


def draw():
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "all"
        run("git", "init", "-q", "--bare", "-b", "main", repo)
        run("git", "-C", repo, "fetch", "-q", ROOT, "refs/tags/*:refs/tags/*",
            *(f"refs/remotes/origin/{b}:refs/heads/{b}" for b in ("main*", "dev*", "release/*")))
        for agent in ("agent1", "agent2"):
            folder = ROOT / f"worktree-{agent}"
            if not folder.exists():
                continue
            # worktrees share their branches: the agent's own are those whose last commit is in the log of its HEAD
            been = run("git", "-C", folder, "log", "-g", "--format=%H", "HEAD").split()
            refs = [r.split() for r in run("git", "-C", folder, "for-each-ref", "--format=%(objectname) %(refname:short)", "refs/heads").splitlines()]
            own = [b for h, b in refs if h in been and not re.match(r"(main|dev)$|release/", b)]
            if own:
                run("git", "-C", repo, "fetch", "-q", "--no-tags", folder, *(f"refs/heads/{b}:refs/heads/{agent}/{b}" for b in own))
        # git-graph reads its models from the home folder: give it a temporary one, so yours stays as it is
        for place in ("Library/Application Support", ".config"):
            models = Path(tmp) / place / "git-graph/models"
            models.mkdir(parents=True)
            (models / "adlc.toml").write_text(MODEL)
        home = {**os.environ, "HOME": tmp, "XDG_CONFIG_HOME": f"{tmp}/.config"}
        svg = run("git-graph", "--path", repo, "--model", "adlc", "--svg", "--format", "%h %s", env=home)
    # HEAD is only the one of the temporary repo: leave out its label
    svg = re.sub(r"<g>\s*<text[^>]*>\s*HEAD\s*</text>\s*<path[^>]*/>\s*</g>", "", svg)
    # sips draws git-graph's see-through label color as solid black; and the labels need some room on the left
    svg = svg.replace('fill="#00000030" stroke="#00000000"', 'fill="#000" fill-opacity="0.15"')
    x, y, w, h = map(float, re.search(r'viewBox="([^"]+)"', svg)[1].split())
    size = f'viewBox="{x - 40} {y} {w + 60} {h}" width="{2 * (w + 60)}" height="{2 * h}"'
    white = f'<rect x="{x - 40}" y="{y}" width="{w + 60}" height="{h}" fill="#fff"/>'
    return re.sub(r"<svg [^>]*>", f'<svg xmlns="http://www.w3.org/2000/svg" font-family="monospace" font-size="12" {size}>{white}', svg, count=1)


step = int(sys.argv[1])  # diagram.py has checked it
if not shutil.which("git-graph"):
    sys.exit(print("no git-graph picture: install it with 'brew install git-graph' (walkthrough/README.md)"))
svg = Path(sys.argv[2]) / f"step-{step:02d}" / "git-graph.svg"  # diagram.py has made the folder
try:
    svg.write_text(draw())
except subprocess.CalledProcessError as error:
    sys.exit(f"no git-graph picture: {' '.join(error.cmd[:3])} failed: {error.stderr.strip()}")
png = svg.with_suffix(".png")
try:  # sips comes with macOS; elsewhere the .svg stays, and opens in a browser
    run("sips", "-s", "format", "png", svg, "--out", png)
    svg.unlink()
except (OSError, subprocess.CalledProcessError):
    png = svg
print(png.as_uri())
