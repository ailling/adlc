"""Serve app/backlog.txt as plain text. That is the whole app."""
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BACKLOG = Path(__file__).with_name("backlog.txt")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.reply(BACKLOG.read_text(encoding="utf-8"))
        elif self.path == "/health":
            self.reply("ok\n")
        elif self.path == "/version":  # the deploy passes it in: 1.3.0 and 1.3.0-rc.2 are one image, so the image cannot know
            self.reply(os.environ.get("APP_VERSION", "unknown") + "\n")
        else:
            self.send_error(404)

    def reply(self, text):
        body = text.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def make_server(host, port):
    # one thread per connection: a browser keeps a spare one open and silent, and a plain HTTPServer would answer nobody else meanwhile
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # so that the icons print everywhere, also in a small Docker image
    port = int(os.environ.get("PORT", "8000"))
    print(f"serving {BACKLOG} on http://localhost:{port}")
    server = make_server("", port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:  # Ctrl+C is the normal way to stop, so no traceback and exit code 0
        print(f"\nstopped. final backlog:\n{BACKLOG.read_text(encoding='utf-8')}", end="")
