"""Starting over in Linear, more than once. Without Linear: `Workspace` stands in for it."""
import linear
import pytest


class Workspace:
    """Like Linear, it keeps an identifier for the team that ever had it, until that team is deleted."""

    def __init__(self, refuses="nothing"):
        self.refuses = refuses
        self.teams = {"team 0": ["APP"]}  # each team with its identifiers: the last one is in use

    def ask(self, query, **v):
        if self.refuses in query:
            raise SystemExit("Linear says: no")
        if "teamCreate" in query:
            self.claim(v["i"]["key"])
            new = f"team {int(max(self.teams).split()[1]) + 1}"
            self.teams[new] = [v["i"]["key"]]
            return {"teamCreate": {"team": {"id": new}}}
        if "teamDelete" in query:
            assert len(self.teams) > 1, "Linear does not delete your only team"
            del self.teams[v["id"]]
        elif "teamUpdate" in query:
            self.claim(v["i"]["key"])
            self.teams[v["id"]].append(v["i"]["key"])
        else:
            return {"team": {"issues": {"nodes": []}, "projects": {"nodes": []}}}
        return {}

    def claim(self, key):
        assert not any(key in keys for keys in self.teams.values()), f"already using the identifier {key}"


@pytest.fixture
def yes(monkeypatch):
    """A person in a terminal who types APP."""
    monkeypatch.setattr("sys.stdin.isatty", lambda: True, raising=False)
    monkeypatch.setattr("builtins.input", lambda question: "APP")


def test_a_team_can_be_reset_again_and_again(monkeypatch, yes):
    workspace = Workspace()
    monkeypatch.setattr(linear, "ask", workspace.ask)
    for _ in range(3):
        (now,) = workspace.teams
        linear.reset({"id": now, "name": "Application Team"}, "APP", dry_run=False)
        (new,) = workspace.teams
        assert new != now
        assert workspace.teams[new][-1] == "APP"


@pytest.mark.parametrize("refuses, teams, says", [
    ("teamCreate", ["team 0"], "no$"),
    ("teamDelete", ["team 0", "team 1"], "delete the empty team"),
    ("teamUpdate", ["team 1"], "give it the name Application Team and the identifier APP"),
])
def test_when_linear_refuses_it_says_what_is_left(monkeypatch, yes, refuses, teams, says):
    workspace = Workspace(refuses)
    monkeypatch.setattr(linear, "ask", workspace.ask)
    with pytest.raises(SystemExit, match=says):
        linear.reset({"id": "team 0", "name": "Application Team"}, "APP", dry_run=False)
    assert list(workspace.teams) == teams
