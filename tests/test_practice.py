"""Exercise the actual built book, worker and WASM runtime over local HTTP."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import threading
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import expect, sync_playwright
import pytest


ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "_build/html"
ANSWERS = {
    "math": "print(15+27)\nprint(100-42)\nprint(8*7)",
    "stars": "for n in range(1, 6):\n    print('*' * n)",
    "types": 'print(int("100") + 50)',
    "degrees": "print(int((77 - 32) * 5 / 9))",
    "parity": 'print("Odd!" if 17 % 2 else "Even!")',
    "age": 'print("Teenager" if 13 <= 13 <= 19 else "Adult")',
    "grades": "def grade(hours):\n    return 10 * hours + 40\nprint(grade(5))",
    "movies": 'def genre(text):\n    return "Comedy" if "funny" in text else "Drama"\nprint(genre("A funny spy"))',
    "binary": 'print(format(25, "b"))',
    "storage": "print(3 * 1920 * 1080)",
}


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    assert (BOOK / "practice/runtime/pyodide.asm.wasm").is_file(), "Build the book first"
    root = tmp_path_factory.mktemp("site")
    (root / "playground").symlink_to(BOOK, target_is_directory=True)
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM"))
            yield browser, f"http://127.0.0.1:{server.server_port}/playground/"
            browser.close()
        server.shutdown()


@pytest.fixture
def phone(site):
    browser, root = site
    page = browser.new_page(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
    errors = []
    requests = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: requests.append(r.url))
    page.on("response", lambda r: errors.append(r.url) if not r.ok and r.status != 304 else None)
    yield page, root, requests
    assert not errors
    assert all(url.startswith(root) or url.startswith("blob:") for url in requests)
    page.context.close()


def run(page, code):
    page.locator("#editor").fill(code)
    page.locator("#run").press("Enter")
    expect(page.locator("#stop")).to_be_hidden(timeout=65000)
    page.locator("#check").press("Enter")


@pytest.mark.parametrize("slug", ANSWERS)
def test_exercise(phone, slug):
    page, root, requests = phone
    page.goto(root + "practice/index.html#" + slug)
    editor = page.get_by_role("textbox", name="Python")
    expect(editor).to_be_visible()
    expect(page.locator("#choose")).to_have_value(slug)
    assert editor.input_value()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.locator("#answer")).to_be_hidden()
    page.locator("#hint summary").press("Enter")
    expect(page.locator("#hint p")).to_be_visible()
    page.locator("#check").press("Enter")
    status = page.get_by_role("status")
    expect(status).to_contain_text("Run first")
    assert not any("/runtime/" in url or "worker.js" in url for url in requests)

    run(page, 'print("oops")')
    expect(status).to_contain_text("expected")
    expect(page.locator("#count")).to_have_text("0 of 10 done")
    assert any(url.endswith(".wasm") for url in requests)
    page.locator("#answer summary").press("Enter")
    solution = page.locator("#answer pre")
    expect(solution).to_be_visible()
    assert solution.inner_text().strip()
    run(page, "print(")
    expect(status).to_contain_text("SyntaxError on line 1")

    editor.fill("while True:\n    pass")
    page.locator("#run").tap()
    expect(status).to_contain_text("Running.", timeout=65000)
    page.locator("#theme").tap()
    expect(page.locator("html")).to_have_class("light")
    page.locator("#stop").press("Enter")
    expect(status).to_contain_text("Stopped.")
    expect(page.locator("#count")).to_have_text("0 of 10 done")

    run(page, ANSWERS[slug])
    expect(status).to_contain_text("Correct!")
    run(page, solution.inner_text())
    expect(status).to_contain_text("Correct!")
    page.reload()
    expect(page.locator("#count")).to_have_text("1 of 10 done")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    lesson = urljoin(page.url, page.locator("#lesson").get_attribute("href"))
    assert urlsplit(lesson).fragment == "practice-" + slug
    document = (BOOK / urlsplit(lesson).path.removeprefix("/playground/")).read_text()
    assert f'id="practice-{slug}" href="../practice/index.html#{slug}"' in document


def test_progress_and_timeout(phone):
    page, root, _ = phone
    page.goto(root + "practice/index.html")
    expect(page.locator("#theme")).to_contain_text("Light mode")
    run(page, ANSWERS["math"])
    page.locator("#editor").fill("while True: pass")
    page.locator("#check").press("Enter")
    expect(page.get_by_role("status")).to_contain_text("Run first")
    page.locator("#run").press("Enter")
    expect(page.get_by_role("status")).to_contain_text("Stopped after", timeout=65000)
    with page.expect_download() as event:
        page.locator("#download").press("Enter")
    assert json.loads(event.value.path().read_text()) == {"math": "complete"}
    page.locator("#clear").press("Enter")
    page.get_by_role("button", name="Clear progress").press("Enter")
    page.reload()
    expect(page.locator("#count")).to_have_text("0 of 10 done")
    expect(page.locator("#answer")).to_be_hidden()


def test_book_links(site):
    """Check paths and fragment IDs, including links created by the exercise app."""
    from bs4 import BeautifulSoup
    from urllib.parse import unquote

    browser, root = site
    page = browser.new_page()
    page.goto(root + "practice/index.html")
    ids = {}
    links = []
    for path in BOOK.rglob("*.html"):
        if "_static" in path.parts:  # Sphinx also ships unrendered theme macros.
            continue
        content = page.content() if path == BOOK / "practice/index.html" else path.read_text()
        soup = BeautifulSoup(content, "html.parser")
        ids[path] = {node["id"] for node in soup.select("[id]")}
        for node in soup.select("[href], [src]"):
            url = node.get("href", node.get("src"))
            target = urlsplit(url)
            if target.scheme or target.netloc:
                continue
            dest = (path.parent / unquote(target.path)).resolve() if target.path else path
            if dest.is_dir():
                dest /= "index.html"
            links.append((path, dest, unquote(target.fragment)))
    page.close()
    broken = [
        (src.relative_to(BOOK), dest, fragment)
        for src, dest, fragment in links
        if not dest.is_file() or (fragment and dest in ids and fragment not in ids[dest])
    ]
    print(f"Checked {len(links)} links and assets across {len(ids)} pages")
    assert not broken
