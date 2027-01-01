"""Draw the walkthrough so far as a picture: `task diagram -- 3` writes step-03/story.png in the work log of this run.

It reads the real commits, branches and tags from the three folders (this one, worktree-agent1, worktree-agent2), so it
shows what happened, not what should have. The story's commit numbers (001, 002, ...) are looked up by commit message.
"""
import html
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS = {name: ROOT / f"worktree-{name}" for name in ("agent1", "agent2")}
START = "v1.2.4"
CORAL, GREY = "#F4605A", "#8A8FA3"
LANES = {  # name: (y, color, title, subtitle)
    "main": (150, "#2B3FD6", "main", "= production"),
    "release": (247, "#B8791A", "release", "QA, UAT"),
    "dev": (344, "#3A3F55", "dev", "integration"),
    "agent2": (441, "#7B3FA8", "Agent 2", "worktree-agent2"),
    "agent1": (538, "#12907F", "Agent 1", "worktree-agent1"),
}
# commit message: [(its number in the story, the step that makes it), ...]; a rebase makes a message appear twice
STORY = {
    "refactor(APP-1): reshape data formatting for export": [(2, 1), (7, 4)],
    "fix(APP-3): handle null data": [(3, 2)],
    "feat(APP-1): export data to csv": [(4, 1), (8, 4)],
    "test(APP-1): cover the csv export": [(5, 1), (9, 4)],
    "fix(APP-3): handle null data (#)": [(6, 3)],
    "test(APP-1): csv export handles null data": [(10, 4)],
    "feat(APP-1): export data to csv (#)": [(11, 5)],
    "fix(APP-5): quote csv values that contain commas": [(12, 7)],
    "fix(APP-5): quote csv values that contain commas (#)": [(13, 7)],
    "chore: forward-merge release/1.3.0 into dev": [(14, 7)],
    "chore(release): 1.3.0": [(15, 10)],
    "chore: back-merge main into dev after 1.3.0": [(16, 11)],
    "feat(APP-2): export data to excel": [(17, 12)],
    "feat(APP-2): export data to excel (#)": [(18, 12)],
    "fix(APP-4): keep late records on ingest": [(19, 13)],
    "fix(APP-4): keep late records on ingest (#)": [(20, 14)],
    "chore: back-merge main into dev after 1.3.1": [(21, 16)],
    "chore(release): 1.4.0": [(22, 17)],
    "chore: back-merge main into dev after 1.4.0": [(23, 17)],
}
TAG_STEP = {"v1.2.5-dev.1": 3, "v1.3.0-dev.1": 5, "v1.3.0-rc.1": 6, "v1.3.0-rc.2": 7, "v1.3.0-dev.2": 7, "v1.3.0": 10,
            "v1.4.0-dev.1": 12, "v1.3.1": 14, "v1.4.0-dev.2": 16, "v1.4.0-rc.1": 17, "v1.4.0": 17}


def git(folder, *args):
    run = subprocess.run(["git", "-C", str(folder), *args], check=False, capture_output=True, text=True)
    return run.stdout.strip() if run.returncode == 0 else ""


def commits(folder, *which):
    """{hash: {parents, subject}} for everything after the starting tag, oldest first."""
    out = git(folder, "log", "--topo-order", "--reverse", "--format=%H%x09%P%x09%s", *which, "--not", base)
    return {h: {"parents": p.split(), "subject": s} for h, p, s in (l.split("\t", 2) for l in out.splitlines())}


def first_parents(tip):
    return git(ROOT, "rev-list", "--first-parent", tip, "--not", base).split() if tip else []


def read_story():
    """Put every commit in a lane. Returns the commits and the extra places where a branch starts on another lane."""
    has = lambda ref: git(ROOT, "rev-parse", "-q", "--verify", ref + "^{commit}")
    all_ = commits(ROOT, *filter(has, ("origin/main", "origin/dev")), "--remotes=origin/release/*", "--tags")
    dev, main = first_parents(has("origin/dev")), first_parents(has("origin/main"))
    tips = {}  # the end of each release branch: once that is deleted, its last candidate
    for tag in git(ROOT, "tag", "--list", "v*-rc.*", "--sort=version:refname").split():
        tips[tag[1:].split("-")[0]] = has(tag)
    tips = {v: has(f"origin/release/{v}") or tip for v, tip in {"1.3.0": "", "1.4.0": "", **tips}.items()}
    release = [h for tip in tips.values() for h in first_parents(tip) if h not in dev]
    for lane, chain in (("release", release), ("main", main), ("dev", dev)):
        for h in chain:
            if h in all_:
                all_[h]["lane"] = lane
    kept = commits(ROOT, "--branches")
    for lane, folder in AGENTS.items():
        # worktrees share their branches, but each has a HEAD of its own. Its log says which commits this agent made, and still
        # knows the ones that a rebase replaced
        been = git(folder, "log", "-g", "--format=%H", "HEAD").split()
        for h, c in (commits(folder, *been) if been else {}).items():
            if h not in all_:
                all_[h] = {**c, "lane": lane, "old": h not in kept}
    all_ = {h: c for h, c in all_.items() if "lane" in c}
    starts = [("dev", base)] if has("origin/dev") else []
    for tip in filter(None, tips.values()):
        starts.append(("release", next((h for h in git(ROOT, "rev-list", "--first-parent", tip).split() if h not in release), base)))
    return all_, starts


def number(all_):
    """Give each commit its number in the story and the step that made it."""
    seen = {}
    for h, c in sorted(all_.items(), key=lambda i: not i[1].get("old")):  # replaced commits come first
        key = re.sub(r" \(#\d+\)$", " (#)", c["subject"])
        n = seen[key] = seen.get(key, -1) + 1
        c["num"], c["step"] = STORY[key][n] if n < len(STORY.get(key, [])) else (None, None)
    last = 0
    for c in all_.values():  # anything that is not in the story goes right after what came before it
        last = c["order"] = c["num"] or last + 0.01


def esc(s):
    return html.escape(str(s))


def text(x, y, s, size=13, color="#1E2235", weight="normal", anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def label(x, y, s, size, color, **more):
    """Text with a white edge, so it stays readable on top of a line."""
    edge = 'stroke="#fff" stroke-width="5" stroke-linejoin="round" ' + more.pop("extra", "")
    font = edge.split('round" ')[1]
    return text(x, y, s, size, "#fff", extra=edge, **more) + text(x, y, s, size, color, extra=font, **more)


def pill(x, y, s, color, new):
    w = len(s) * 6.7 + 16
    fill, ink = (CORAL, "#fff") if new else ("#fff", color)
    return (f'<rect x="{x - w / 2}" y="{y - 10}" width="{w}" height="19" rx="9.5" fill="{fill}" '
            f'stroke="{CORAL if new else color}" stroke-width="1.4"/>' + text(x, y + 4, s, 11, ink, "bold", "middle"))


def draw(step):
    all_, starts = read_story()
    number(all_)
    order = sorted(all_, key=lambda h: all_[h]["order"])
    col = {base: 0, **{h: i + 1 for i, h in enumerate(order)}}
    X = lambda h: 235 + col[h] * 74
    width = max(1080, X(order[-1]) + 110 if order else 0)
    at = {h: (X(h), LANES[c["lane"]][0]) for h, c in all_.items()}
    at[base] = (X(base), LANES["main"][0])
    copies = {(lane, h): (X(h), LANES[lane][0]) for lane, h in starts}
    old = lambda h: all_.get(h, {}).get("old")
    out, top = [], []

    def line(a, b, color, dash="", faded=False, name=""):
        (x1, y1), (x2, y2) = a, b
        bend = (x2 - x1) / 2 if y1 != y2 else 0
        out.append(f'<path d="M{x1} {y1} C{x1 + bend} {y1} {x2 - bend} {y2} {x2} {y2}" fill="none" stroke="{color}" '
                   f'stroke-width="2.5" stroke-dasharray="{dash}" opacity="{0.35 if faded else 1}"/>')
        if name:  # the name of the pull request, in the middle of its line
            top.append(label((x1 + x2) / 2, (y1 + y2) / 2 + 4, name, 11, color, weight="bold", anchor="middle"))

    # lanes
    for lane, (y, color, title, sub) in LANES.items():
        out.append(f'<line x1="205" x2="{width - 30}" y1="{y}" y2="{y}" stroke="#DDE0EE" stroke-width="1"/>')
        out += [text(30, y, title, 15, color, "bold"), text(30, y + 16, sub, 11, GREY)]
    # a branch that starts at a commit on another lane: the same commit, joined by dots
    for (lane, h), spot in copies.items():
        line(at[h], spot, LANES[lane][1], "2 4")
    # parents
    for h, c in all_.items():
        for i, p in enumerate(c["parents"]):
            if p in at:
                # one commit can be on two lanes. Agents start from the newest branch: the release branch (which shares
                # its first commit with dev), or dev (which shares its first commit with main)
                lanes = ("release", "dev") if c["lane"] in AGENTS else (c["lane"],)
                start = next((copies[n, p] for n in lanes if (n, p) in copies), at[p])
                # main only gets merge commits from the release pull request
                merged = copies.get(("release", p), at[p]) if c["lane"] == "main" else at[p]
                line(start if i == 0 else merged, at[h], LANES[c["lane"]][1], faded=old(h),
                     name="PR" if i and c["lane"] == "main" else "")
    # a squash merge has no link to its branch in git, so find the branch by its ticket
    for h, c in all_.items():
        ticket = re.search(r"\((APP-\d+)\).*\((#\d+)\)$", c["subject"])
        if ticket:
            tips = [b for b in order if all_[b]["lane"] in AGENTS and not old(b) and ticket[1] in all_[b]["subject"]]
            if tips:
                line(at[tips[-1]], at[h], LANES[all_[tips[-1]]["lane"]][1], "6 5", name=f"PR {ticket[2]}")

    def node(h, spot, color):
        c = all_.get(h, {"num": 1, "step": 0})
        x, y = spot
        ring = f'<circle cx="{x}" cy="{y}" r="22" fill="none" stroke="{CORAL}" stroke-width="3"/>' if c["step"] == step and step else ""
        name = f'{c["num"]:03d}' if c["num"] else "?"
        top.append(f'<g opacity="{0.35 if old(h) else 1}">{ring}<circle cx="{x}" cy="{y}" r="17" fill="{color}"/>'
                   + text(x, y + 4, name, 12, "#fff", "bold", "middle")
                   + label(x, y + 35, h[:7], 10, GREY, anchor="middle", extra='font-family="Menlo, monospace"') + "</g>")

    node(base, at[base], LANES["main"][1])
    for (lane, h), spot in copies.items():
        node(h, spot, LANES[lane][1])
    for h, c in all_.items():
        node(h, at[h], LANES[c["lane"]][1])

    # version tags
    for row in git(ROOT, "for-each-ref", "--format=%(refname:short) %(objectname) %(*objectname)", "refs/tags/v*").splitlines():
        tag, *ids = row.split()
        h, lane = ids[-1], "release" if "-rc." in tag else "dev" if "-dev." in tag else "main"
        if h in at:
            x, y = copies.get((lane, h), at[h])
            top.append(pill(x, y - 34, tag, LANES[lane][1], TAG_STEP.get(tag) == step))

    # agents: the name of each branch, and where the agent is now
    for lane, folder in AGENTS.items():
        y, color = LANES[lane][:2]
        for branch in git(folder, "for-each-ref", "--format=%(refname:short)", "refs/heads").split():
            own = [h for h in order if h in commits(folder, branch) and all_[h]["lane"] == lane]
            if own:
                top.append(label(at[own[0]][0] - 17, y - 27, branch, 11, color, weight="bold"))
        gone = [h for h in order if all_[h]["lane"] == lane and old(h)]
        if gone:
            top.append(label(at[gone[0]][0] - 17, y - 27, "before the rebase", 11, GREY))
        here = git(folder, "rev-parse", "HEAD")
        if here in all_ and all_[here]["lane"] == lane:
            top.append(label(at[here][0], y + 49, f"▲ {LANES[lane][2]} is here", 11, color, weight="bold", anchor="middle"))
        elif here:
            top.append(text(30, y + 31, "waiting on main", 11, color, "bold"))

    # the walkthrough says what is running where, and what each step is called
    guide = (ROOT / "walkthrough/steps-by-hand.md").read_text()
    parts = {int(n): (re.sub(r" \(slide \d+\)$", "", title), body) for n, title, body in
             re.findall(r"^## Step (\d+)\. (.+?)$(.*?)(?=^## |\Z)", guide, re.MULTILINE | re.DOTALL)}
    running = [m for n in sorted(parts) if n <= step for m in re.findall(r"Running now:\*\* (.+)", parts[n][1])]
    y = 625
    for i, item in enumerate(running[-1].replace("*", "").split(" · ") if running else []):
        name, value = item.split(" ", 1)
        x, value = 30 + i * 215, "none" if value == "nothing" else value
        out.append(f'<rect x="{x}" y="{y}" width="200" height="54" rx="7" fill="#F4F6FC" stroke="#C9CEE4"/>')
        out += [text(x + 12, y + 20, name if name == "QA" or name == "UAT" else name.capitalize(), 11, GREY),
                text(x + 12, y + 42, value, 16, weight="bold")]
    new = [h for h in order if all_[h]["step"] == step]
    y = 710
    out.append(text(30, y, "New commits in this step", 13, CORAL, "bold"))
    for i, h in enumerate(new):
        out.append(text(30, y + 22 + i * 19, f'{all_[h]["num"]:03d}  {h[:7]}  {LANES[all_[h]["lane"]][2]}: {all_[h]["subject"]}', 12))
    if not new:
        out.append(text(30, y + 22, "None", 12, GREY))
    height = y + 60 + 19 * max(1, len(new))
    legend = "Coral: new in this step    Dashed: pull request, squash-merged    Dotted: a branch starts here    Faded: replaced by the rebase"
    out += [text(30, height - 16, legend, 11, GREY),
            text(30, 42, f"Step {step}. {parts[step][0]}", 22, weight="bold"),
            text(30, 66, f"One repo, three folders: Human in {ROOT.name}, Agent 1 in worktree-agent1, Agent 2 in worktree-agent2", 12, GREY)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width * 2}" height="{height * 2}" viewBox="0 0 {width} {height}" '
            f'font-family="Helvetica, Arial, sans-serif"><rect width="{width}" height="{height}" fill="#fff"/>'
            + "\n".join(out + top) + "</svg>")


if len(sys.argv) != 3 or not sys.argv[1].isdigit() or int(sys.argv[1]) > 17:
    sys.exit("usage: task diagram -- <step 0 to 17>")
step = int(sys.argv[1])
base = git(ROOT, "rev-parse", "-q", "--verify", START + "^{commit}")
if not base:
    sys.exit(f"the tag {START} is missing: start the walkthrough at step 0")
folder = Path(sys.argv[2]) / f"step-{step:02d}"
folder.mkdir(parents=True, exist_ok=True)
svg = folder / "story.svg"
svg.write_text(draw(step))
png = svg.with_suffix(".png")
try:  # sips comes with macOS; elsewhere the .svg stays, and opens in a browser
    subprocess.run(["sips", "-s", "format", "png", str(svg), "--out", str(png)], check=True, capture_output=True)
    svg.unlink()
except (OSError, subprocess.CalledProcessError):
    png = svg
print(png.as_uri())
