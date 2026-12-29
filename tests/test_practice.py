"""Test real Pyodide under a deployment prefix on touch-sized browser pages."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import expect, sync_playwright
import pytest

from practice_cases import RIGHT, WRONG

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "_build/html"
ENGINE = os.getenv("PRACTICE_BROWSER", "chromium")
ITEMS = json.loads(
    (ROOT / "practice/exercises.js")
    .read_text()
    .split("=", 1)[1]
    .strip()
    .removesuffix(";")
)


@pytest.fixture(scope="module")
def site(tmp_path_factory):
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


def run(page, code):
    page.locator("#editor").fill(code)
    page.locator("#run").press("Enter")
    expect(page.locator("#stop")).to_be_hidden(timeout=65000)
    page.locator("#check").press("Enter")


def submit(page, code, correct):
    run(page, code)
    expect(page.locator("#feedback")).to_have_class("good" if correct else "error")
    assert page.locator("#feedback").inner_text()


@pytest.mark.parametrize("item", ITEMS, ids=lambda item: item["id"])
def test_exercise(phone, item):
    page, root, requests = phone
    slug = item["id"]
    page.goto(root + "practice/index.html#" + slug)
    editor = page.get_by_role("textbox", name="Python")
    expect(editor).to_be_visible()
    expect(page.locator("#choose")).to_have_value(slug)
    assert editor.input_value() == item["starter"]
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.locator("#answer")).to_be_hidden()
    expect(page.locator("#offline")).to_contain_text("14 MB")
    page.locator("#hint summary").tap()
    expect(page.locator("#hint p")).to_be_visible()
    page.locator("#check").press("Enter")
    status = page.locator("#feedback")
    expect(status).to_contain_text("Run first")
    assert not any("/runtime/" in url for url in requests)

    # Keep the supplied table in place for solutions using the rows variable.
    prefix = item["starter"].splitlines()[0] + "\n" if "rows" in item else ""
    wrong = [prefix + code for code in WRONG[slug]]
    assert len(set(wrong)) >= 4
    for code in wrong:
        submit(page, code, False)
    expect(page.locator("#count")).to_have_text("0 of 30 done")
    page.locator("#answer summary").tap()
    expect(page.locator("#answer pre")).to_be_visible()

    submit(page, "n = 1\nprint(", False)
    expect(status).to_contain_text("SyntaxError on line 2")
    expect(status).to_contain_text("Check this line")
    expect(page.locator("#lines mark")).to_have_text("2")
    page.locator("#errorLine").tap()
    assert (
        editor.evaluate("e => e.value.slice(e.selectionStart, e.selectionEnd)")
        == "print("
    )

    right = [prefix + code for code in RIGHT[slug]] + [item["solution"]]
    assert len(set(right)) >= 4
    for code in right:
        submit(page, code, True)
    expect(page.locator("#lines mark")).to_have_count(0)
    if slug == "chart":
        assert page.locator("meter").evaluate_all("bars => bars.map(b => b.value)") == [
            4,
            8,
            6,
        ]

    editor.fill("while True:\n    pass")
    page.locator("#run").tap()
    expect(status).to_contain_text("Running.", timeout=65000)
    page.locator("#theme").tap()
    expect(page.locator("html")).to_have_class("light")
    page.locator("#stop").tap()
    expect(status).to_contain_text("Stopped.")
    page.reload()
    expect(page.locator("#count")).to_have_text("1 of 30 done")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    lesson = urljoin(page.url, page.locator("#lesson").get_attribute("href"))
    assert urlsplit(lesson).fragment == "practice-" + slug
    document = (BOOK / urlsplit(lesson).path.removeprefix("/playground/")).read_text()
    assert f'id="practice-{slug}" href="../practice/index.html#{slug}"' in document


def test_path_and_offline(phone):
    page, root, _ = phone
    page.goto(root + "practice/index.html#chart")
    assert len(ITEMS) == 30
    expect(page.locator("#list details")).to_have_count(6)
    page.locator("#placement summary").tap()
    for answer in ["8", "red", "return"]:
        page.locator(f'input[value="{answer}"]').tap()
    page.locator("#quiz .primary").tap()
    page.locator("#jump").tap()
    expect(page.locator("#choose")).to_have_value("lookup")
    expect(page.locator("#count")).to_have_text("0 of 30 done")
    page.locator("#prev").tap()
    expect(page.locator("#next")).to_contain_text("Next set")
    submit(page, ITEMS[19]["solution"], True)
    expect(page.locator("#offline")).to_contain_text("Ready offline", timeout=15000)
    page.context.set_offline(True)
    page.reload()
    expect(page.locator("#choose")).to_have_value("colon")
    page.locator("#next").tap()
    submit(page, ITEMS[20]["solution"], True)
    page.locator("#choose").select_option("chart")
    submit(page, "chart([4,8,6])", True)
    expect(page.locator("meter")).to_have_count(3)


def test_two_tabs(phone):
    page, root, _ = phone
    page.goto(root + "practice/index.html")
    other = page.context.new_page()
    other.goto(root + "practice/index.html#stars")
    submit(page, ITEMS[0]["solution"], True)
    expect(other.locator("#count")).to_have_text("1 of 30 done")
    # Simulate a queued storage event. The second tab must re-read before writing.
    other.evaluate(
        "window.addEventListener('storage', e => e.stopImmediatePropagation(), true)"
    )
    page.locator("#choose").select_option("types")
    submit(page, ITEMS[2]["solution"], True)
    submit(other, ITEMS[1]["solution"], True)
    expect(page.locator("#count")).to_have_text("3 of 30 done")
    page.reload()
    expect(page.locator("#count")).to_have_text("3 of 30 done")
    other.locator("#clear").tap()
    other.get_by_role("button", name="Clear progress").tap()
    expect(page.locator("#count")).to_have_text("0 of 30 done")
    expect(page.locator("#answer")).to_be_hidden()


def test_fresh_clone(phone):
    page, root, _ = phone
    # Serve the untouched clone, including in environments which block file URLs.
    page.goto(urljoin(root, "../clone/index.html"))
    expect(page.locator("#setup")).to_contain_text("python scripts/serve_practice.py")
    expect(page.locator("#run")).to_be_hidden()
    assert (ROOT / "scripts/serve_practice.py").is_file()


def test_content_and_build():
    readme = (ROOT / "README.md").read_text()
    counted = subprocess.check_output(
        [sys.executable, str(ROOT / "scripts/count_content.py")], text=True
    )
    assert counted.strip() in readme
    assert "Learning Hours" not in readme
    for name in ("AI_DESIGN_FIX_PROMPT", "TESTING_NOTES", "gpt_work_log"):
        assert (ROOT / (name + ".md")).exists()
        assert not list(BOOK.rglob(name + ".*"))
    for requirements in ("requirements.txt", "requirements-notebooks.txt"):
        assert any(
            dep.startswith("pytest-cov>=")
            for dep in (ROOT / requirements).read_text().splitlines()
        )
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--cov=tools.check_notebooks",
            "--collect-only",
            "-q",
            "tests/test_check_notebooks.py",
        ],
        cwd=ROOT,
        check=True,
    )


def test_progress_and_timeout(phone):
    page, root, _ = phone
    page.goto(root + "practice/index.html")
    expect(page.locator("#theme")).to_contain_text("Light mode")
    run(page, ITEMS[0]["solution"])
    page.locator("#editor").fill("while True: pass")
    page.locator("#check").press("Enter")
    expect(page.locator("#feedback")).to_contain_text("Run first")
    page.locator("#run").press("Enter")
    expect(page.locator("#feedback")).to_contain_text("Stopped after", timeout=65000)
    with page.expect_download() as event:
        page.locator("#download").press("Enter")
    assert json.loads(event.value.path().read_text()) == {"math": "complete"}
    page.locator("#clear").press("Enter")
    page.get_by_role("button", name="Clear progress").press("Enter")
    page.reload()
    expect(page.locator("#count")).to_have_text("0 of 30 done")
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
        content = (
            page.content() if path == BOOK / "practice/index.html" else path.read_text()
        )
        soup = BeautifulSoup(content, "html.parser")
        ids[path] = {node["id"] for node in soup.select("[id]")}
        for node in soup.select("[href], [src]"):
            url = node.get("href", node.get("src"))
            target = urlsplit(url)
            if target.scheme or target.netloc:
                continue
            dest = (
                (path.parent / unquote(target.path)).resolve() if target.path else path
            )
            if dest.is_dir():
                dest /= "index.html"
            links.append((path, dest, unquote(target.fragment)))
    page.close()
    broken = [
        (src.relative_to(BOOK), dest, fragment)
        for src, dest, fragment in links
        if not dest.is_file()
        or (fragment and dest in ids and fragment not in ids[dest])
    ]
    print(f"Checked {len(links)} links and assets across {len(ids)} pages")
    assert not broken


def test_worker_deadline_without_ui_timer(phone):
    """WebKit may defer terminate() while WebAssembly is running."""
    page, root, _ = phone
    page.goto(root + "practice/index.html")
    result = page.evaluate("""() => new Promise(resolve => {
      const worker = new Worker('worker.js');
      let timer = setTimeout(() => finish('load timeout'), 60000);
      function finish(message) {
        clearTimeout(timer);
        worker.terminate();
        resolve(message);
      }
      worker.onmessage = ({data}) => {
        if (data.type === 'ready') {
          clearTimeout(timer);
          timer = setTimeout(() => finish('run timeout'), 12000);
        } else {
          finish(data.error);
        }
      };
      worker.postMessage({code: 'while True: pass'});
    })""")
    assert "Stopped after 5 seconds" in result
