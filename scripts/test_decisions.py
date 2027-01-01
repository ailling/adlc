"""How an answer is read, and what the gate lets through. Without Linear: `found` stands in for it."""
import re
import subprocess

import decisions
import pytest

YES_NO = ["approve", "reject"]


def ticket(*bodies, user="me", assignee="me"):
    comments = [{"body": b, "createdAt": str(n), "url": "u", "user": {"id": user}, "botActor": None} for n, b in enumerate(bodies)]
    return {"identifier": "APP-6", "url": "u", "assignee": assignee and {"id": assignee}, "comments": {"nodes": comments}}


@pytest.mark.parametrize("body, expected", [
    ("approve", "approve"), ("**Approve**\nlooks good", "approve"), ("Yes!", "approve"), ("no.\nthe columns shift", "reject"),
    ("> approve\n\nNo, not yet", None), ("approve, but only after the fix", None), ("ok, but not yet", None), ("approve?", None),
    ("not approve", None), ("🤖 approve", None), ("", None),
])
def test_only_a_bare_answer_counts(body, expected):
    assert decisions.answer(ticket(body), YES_NO)[0] == expected


def test_the_newest_comment_of_the_assignee_counts():
    assert decisions.answer(ticket("approve", "reject"), YES_NO)[0] == "reject"
    assert decisions.answer(ticket("approve", "wait, stop"), YES_NO)[0] is None
    assert decisions.answer(ticket("approve", user="somebody else"), YES_NO)[0] is None
    assert decisions.answer(ticket("approve", assignee=None), YES_NO)[0] is None


@pytest.mark.parametrize("environment, version, passes", [
    ("integration", "1.4.0-dev.1", True), ("uat", "1.3.0-rc.1", False), ("uat", "1.3.0-rc.2", True), ("production", "1.3.0-rc.2", False),
    ("production", "1.2.4", True), ("uat", "1.2.4", True),  # from before the gates
    ("production", "1.3.0", True), ("uat", "1.3.0", True),  # approved, and an older release by now
    ("production", "1.3.1", False),  # rejected, and still so when 1.3.2 exists
    ("production", "1.3.2", False),  # never asked
])
def test_the_gate(monkeypatch, environment, version, passes):
    asked = {"uat-1.3.0-rc.1": "reject", "uat-1.3.0-rc.2": "approve", "production-1.3.0": "approve", "production-1.3.1": "reject"}
    tags = "v1.2.4\nv1.3.0-rc.1\nv1.3.0-rc.2\nv1.3.0\nv1.3.1\nv1.3.2\n"
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout=tags))
    monkeypatch.setattr(decisions, "find", lambda name, repo: ("", {"issues": {"nodes": [ticket(asked[name])] if name in asked else []}}))
    monkeypatch.setenv("LINEAR_API_KEY", "not a key")
    monkeypatch.setenv("GITHUB_REPOSITORY_ID", "1")
    if passes:
        decisions.gate(environment, version)
    else:
        with pytest.raises(SystemExit, match="refused"):
            decisions.gate(environment, version)


def test_every_decision_on_the_page_can_be_asked():
    names = re.findall(r"^## (\S+)$", decisions.PAGE.read_text(encoding="utf-8"), re.MULTILINE)
    assert len(names) == 11
    for name in names:
        settings, answers, text = decisions.read(name)
        assert settings["story"] in ["any", *answers]
        assert "In the walkthrough" not in text
