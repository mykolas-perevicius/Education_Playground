"""Serve a local practice build with Python alone, including in a fresh clone."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from practice_assets import copy_practice

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_build/html"


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        # The standalone command does not require a local Sphinx installation.
        if (
            path.startswith(("/easy/", "/medium/", "/README.html"))
            and not Path(self.translate_path(path)).exists()
        ):
            self.send_response(302)
            self.send_header(
                "Location",
                "https://mykolas-perevicius.github.io/Education_Playground/playground"
                + path,
            )
            self.end_headers()
            return
        super().do_GET()


if __name__ == "__main__":
    copy_practice(ROOT, SITE, ROOT / "_build")
    with ThreadingHTTPServer(
        ("127.0.0.1", 8000), partial(Handler, directory=SITE)
    ) as server:
        print("Open http://127.0.0.1:8000/practice/index.html", flush=True)
        server.serve_forever()
