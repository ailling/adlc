import socket
import threading
import urllib.request

import pytest
from server import BACKLOG, make_server

pytestmark = pytest.mark.integration  # every test here goes through a running server


@pytest.fixture
def url():
    server = make_server("127.0.0.1", 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    # like a browser: one more connection that says nothing. Everyone else must still get an answer
    with socket.create_connection(server.server_address):
        yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def get(url):
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.read().decode("utf-8")


def test_home_shows_the_backlog(url):
    assert get(url + "/") == BACKLOG.read_text(encoding="utf-8")


def test_health_and_version(url, monkeypatch):
    assert get(url + "/health") == "ok\n"
    monkeypatch.delenv("APP_VERSION", raising=False)
    assert get(url + "/version") == "unknown\n"  # not started by a deploy
    monkeypatch.setenv("APP_VERSION", "1.3.0-rc.2")
    assert get(url + "/version") == "1.3.0-rc.2\n"
