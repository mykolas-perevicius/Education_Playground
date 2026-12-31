"""Shared touch-browser fixtures for the two practice paths."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import threading
from urllib.parse import urljoin

import pytest

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "_build/html"
ENGINE = os.getenv("PRACTICE_BROWSER", "chromium")


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    from playwright.sync_api import sync_playwright

    assert (
        BOOK / "practice/runtime/pyodide.asm.wasm"
    ).is_file(), "Build the book first"
    root = tmp_path_factory.mktemp("site")
    (root / "playground").symlink_to(BOOK, target_is_directory=True)
    (root / "clone").symlink_to(ROOT / "practice", target_is_directory=True)
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as playwright:
            browser = getattr(playwright, ENGINE).launch(
                executable_path=os.getenv(ENGINE.upper())
            )
            yield browser, f"http://127.0.0.1:{server.server_port}/playground/"
            browser.close()
        server.shutdown()


@pytest.fixture
def phone(site):
    browser, root = site
    page = browser.new_context(
        viewport={"width": 402, "height": 874},
        is_mobile=ENGINE != "firefox",
        has_touch=True,
    ).new_page()
    errors = []
    requests = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: requests.append(r.url))
    page.on(
        "response",
        lambda r: errors.append(r.url) if not r.ok and r.status != 304 else None,
    )
    yield page, root, requests
    assert not errors
    assert all(
        url.startswith((root, urljoin(root, "../clone/"), "blob:")) for url in requests
    )
    page.context.close()
