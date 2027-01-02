"""Making .env and logging in gh, without GitHub: `GitHub` stands in for gh."""
import json
import stat
from types import SimpleNamespace

import pytest
import setup_env

GOOD, OTHER, DELETE, BAD = "ghp_" + "a" * 36, "ghp_" + "b" * 36, "ghp_" + "d" * 36, "ghp_" + "x" * 36
FIRST = "gist, read:org, read:packages, repo, workflow"
TEMPLATE = "# a comment\nGH_TOKEN=\n\n# optional\nGH_DELETE_TOKEN=\n"


class GitHub:
    def __init__(self):
        self.tokens = {GOOD: ("me", FIRST), DELETE: ("me", "delete:packages, delete_repo, read:packages"), OTHER: ("you", FIRST)}
        self.login = ""  # the token that gh is logged in with
        self.protocol = "https"
        self.online = True
        self.calls = []

    def gh(self, *command, token=None, give=None, show=False):
        self.calls.append(command)
        code, out, err = 0, "", ""
        if command[:2] == ("api", "user"):
            token = token or self.login
            if not self.online or not token:
                code, err = 1, "error connecting to api.github.com"
            elif token not in self.tokens:
                code, out, err = 1, "HTTP/2.0 401 Unauthorized\r\n\r\n{}", "gh: Bad credentials (HTTP 401)"
            else:
                account, scopes = self.tokens[token]
                out = "HTTP/2.0 200 OK\r\n" + (f"X-Oauth-Scopes: {scopes}\r\n" if scopes is not None else "") + "\r\n" + json.dumps({"login": account}, indent=2)
        elif command[:2] == ("auth", "token"):
            out = self.login + "\n"
        elif command[:2] == ("auth", "login"):
            self.login = give.strip()
        elif command[0] == "config":
            out = self.protocol + "\n"
        return SimpleNamespace(returncode=code, stdout=out, stderr=err)


@pytest.fixture
def run(monkeypatch, tmp_path, capsys):
    """run(pasted..., env="what .env has", answer="y") gives the exit code, .env and what was printed."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GH_TOKEN", raising=False)
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    (tmp_path / ".env.template").write_text(TEMPLATE)
    file = tmp_path / ".env"
    github = GitHub()
    monkeypatch.setattr(setup_env, "gh", github.gh)

    def go(*pasted, env=None, answer="", terminal=True):
        left = list(pasted)
        monkeypatch.setattr("sys.stdin", SimpleNamespace(isatty=lambda: terminal))
        monkeypatch.setattr("getpass.getpass", lambda question: left.pop(0))
        monkeypatch.setattr("builtins.input", lambda question: answer)
        if env is not None:
            file.write_text(env)
        code = setup_env.main()
        said = capsys.readouterr().out
        assert not left, "it asked less often than expected"
        assert stat.S_IMODE(file.stat().st_mode) == 0o600
        assert not any(token in said or token in str(github.calls) for token in (GOOD, OTHER, DELETE, BAD))
        return code, file.read_text(), said

    go.github = github
    return go


def test_both_tokens(run):
    code, env, _ = run(f"  {GOOD} ", DELETE)
    assert (code, env) == (0, TEMPLATE.replace("GH_TOKEN=", f"GH_TOKEN={GOOD}", 1).replace("GH_DELETE_TOKEN=", f"GH_DELETE_TOKEN={DELETE}"))
    assert run.github.login == GOOD
    assert ("auth", "setup-git", "--hostname", "github.com") in run.github.calls


def test_ssh_needs_no_setup_git(run):
    run.github.protocol = "ssh"
    assert run(GOOD, "")[0] == 0
    assert not any("setup-git" in call for call in run.github.calls)


def test_skip_both(run):
    code, env, said = run("", "")
    assert (code, env, run.github.login) == (0, TEMPLATE, "")
    assert "gh auth login" in said


def test_refused_then_good(run):
    code, env, said = run(BAD, "not a token!", GOOD, "")
    assert code == 0 and setup_env.value(env, "GH_TOKEN") == GOOD and "refuses" in said


def test_three_tries(run):
    _, env, said = run(BAD, BAD, BAD, "")
    assert env == TEMPLATE and "stopped after 3 tries" in said


def test_offline_is_not_refused(run):
    run.github.online = False
    _, env, said = run(GOOD, DELETE)
    assert env == TEMPLATE and "could not reach" in said and "refuses" not in said


@pytest.mark.parametrize("scopes, says", [
    ("gist, read:org, repo, workflow", "misses read:packages"),
    ("gist, read:org, repo, workflow, write:packages", ""),
    (FIRST + ", delete_repo", "can delete your repos"),
    (None, "could not be checked"),
])
def test_scopes(run, scopes, says):
    run.github.tokens[GOOD] = ("me", scopes)
    _, env, said = run(GOOD, "")
    assert setup_env.value(env, "GH_TOKEN") == GOOD
    assert says in said and ("warning" in said) == (says not in ("", "could not be checked"))


def test_two_accounts(run):
    _, env, said = run(GOOD, OTHER, "")
    assert setup_env.value(env, "GH_DELETE_TOKEN") == "" and "the same account" in said


def test_keeps_what_is_there(run):
    there = f"LINEAR_API_KEY=lin_1 # mine\nGH_TOKEN='{GOOD}'\nexport GH_DELETE_TOKEN={DELETE}\n"
    code, env, said = run(env=there)
    assert (code, env) == (0, there) and said.count("already set") == 2 and run.github.login == GOOD


def test_adds_a_missing_line(run):
    _, env, _ = run(GOOD, "", env="LINEAR_API_KEY=lin_1")
    assert env == f"LINEAR_API_KEY=lin_1\nGH_TOKEN={GOOD}\n"


def test_an_old_token_can_be_replaced_or_kept(run):
    code, env, _ = run("", "", env=f"GH_TOKEN={BAD}\n")
    assert (code, env) == (1, f"GH_TOKEN={BAD}\n")
    code, env, _ = run(GOOD, "")
    assert (code, env) == (0, f"GH_TOKEN={GOOD}\n")


@pytest.mark.parametrize("answer, login", [("", OTHER), ("n", OTHER), ("y", GOOD)])
def test_a_login_that_works_is_kept_unless_you_say_yes(run, answer, login):
    run.github.login = OTHER
    assert run(GOOD, "", answer=answer)[0] == 0
    assert run.github.login == login


def test_no_terminal(run):
    code, env, said = run(terminal=False)
    assert (code, env, run.github.calls) == (0, TEMPLATE, []) and "a person does that" in said
