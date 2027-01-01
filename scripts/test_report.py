"""Run the tests and print a report for a pull request: how many per kind, which are new, and the coverage.

It is Python and not a task because it counts what pytest and coverage find. "task pr" puts the report in the description.
The exit code is 1 if a test fails or there are none.
"""
import argparse
import io
import os
import re
import subprocess
import sys
from contextlib import redirect_stdout

try:
    import coverage
    import pytest
except ImportError as e:
    sys.exit(f"{e.name} is missing: run task setup first")

APP_DIR = "app"
KINDS = {"unit": "Unit: one thing, by itself", "integration": "Integration: parts together, through the running server"}  # markers: pytest.ini
ICON = {"passed": "✅", "failed": "❌", "skipped": "⏭️"}


class Results:
    """A pytest plugin that remembers each test: {id: [name, kind, outcome]}."""

    def __init__(self):
        self.tests = {}

    def pytest_collection_modifyitems(self, items):
        for item in items:
            kind = next((k for k in KINDS if item.get_closest_marker(k)), "unit")
            self.tests[item.nodeid] = [item.name, kind, "not run"]

    def pytest_runtest_logreport(self, report):
        # a test has three parts: setup, call and teardown. It passed if the call did and nothing else went wrong
        if report.when == "call" or report.outcome != "passed":
            self.tests[report.nodeid][2] = report.outcome


def git(*command):
    return subprocess.run(["git", *command], check=False, capture_output=True, text=True).stdout.strip()


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(map(str, r)) + " |" for r in rows), ""]


def main(base):
    results, said = Results(), io.StringIO()
    cov = coverage.Coverage(data_file=None, source=[APP_DIR], omit=[f"{APP_DIR}/test_*.py"])
    cov.start()
    with redirect_stdout(said):
        code = pytest.main(["-q", "-p", "no:cacheprovider", APP_DIR], plugins=[results])
    cov.stop()
    if code:
        print(said.getvalue(), file=sys.stderr)  # why it failed, for whoever runs this

    tests = list(results.tests.values())
    old = set(re.findall(r"def (test_\w+)", git("grep", "-h", "def test_", base, "--", APP_DIR)))
    new = [t for t in tests if t[0].split("[")[0] not in old]

    def row(label, some):
        count = [sum(t[2] == outcome for t in some) for outcome in ICON]
        return [label, len(some), sum(t in new for t in some), *count]

    files = []
    for name in sorted(cov.get_data().measured_files()):
        _, lines, _, missed, where = cov.analysis2(name)
        files.append((f"`{name[name.rindex(f'/{APP_DIR}/') + 1:]}`", len(lines), len(lines) - len(missed), where or "none"))
    total, covered = sum(f[1] for f in files), sum(f[2] for f in files)

    def percent(part, whole):
        return f"{100 * part // whole}%" if whole else "nothing to cover"  # rounded down: 100% means all

    ran = f"Run on the author's computer, on commit {git('log', '-1', '--format=%h')}"
    if git("status", "--porcelain", APP_DIR):
        ran += " with changes that are not committed"
    if os.environ.get("GITHUB_ACTIONS"):
        ref = os.environ.get("GITHUB_HEAD_REF")  # only on a pull request
        ran = f"Run by GitHub, on {ref} combined with {base.removeprefix('origin/')}" if ref else f"Run by GitHub, on {os.environ.get('GITHUB_REF_NAME')}"
    passed = sum(t[2] == "passed" for t in tests)
    out = [(f"{'❌' if code else '✅'} **{passed} of {len(tests)} tests passed**, {len(new)} new. "
            f"**Coverage: {percent(covered, total)}** of the lines of code in `{APP_DIR}/` ({covered} of {total})."), ""]
    if code and "failed" not in [t[2] for t in tests]:
        out += ["> ❌ pytest could not run everything: see its output.", ""]
    out += table(["Kind", "Tests", "New", "Passed", "Failed", "Skipped"],
                 [*(row(label, [t for t in tests if t[1] == kind]) for kind, label in KINDS.items()), row("**All**", tests)])
    out += table(["Covered file", "Lines of code", "Covered", "Percentage", "Lines that no test runs"],
                 [(name, n, c, percent(c, n), where) for name, n, c, where in files])
    out += ["<details><summary>Every test</summary>", "",
            *(f"- {ICON.get(outcome, '❔ not run:')} `{name}` ({kind}{', new' if t in new else ''})" for t in tests for name, kind, outcome in [t]),
            "", "</details>", "", ran]
    print("\n".join(out))
    return 1 if code else 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="task test:report --")
    p.add_argument("--base", default="origin/main", help="a test that this branch does not have is new")
    sys.exit(main(p.parse_args().base))
