"""Run the SQL exercises against the real in-browser sqlite3 module."""

import json
from pathlib import Path

from playwright.sync_api import expect
import pytest

from sql_cases import RIGHT, WRONG

SQL = "practice/index.html?path=sql"
SOURCE = (Path(__file__).resolve().parents[1] / "practice/sql.js").read_text()
TASKS = json.loads(SOURCE.split("const sqlExercises = ")[1].strip().removesuffix(";"))


def run(page, code):
    page.locator("#editor").fill(code)
    page.locator("#run").press("Enter")
    expect(page.locator("#stop")).to_be_hidden(timeout=65000)
    page.locator("#check").press("Enter")
    return page.locator("#feedback")


def correct(page, code):
    feedback = run(page, code)
    assert feedback.inner_text().startswith("Correct!"), (code, feedback.inner_text())


@pytest.mark.parametrize("start", [0, 5, 10, 15])
def test_queries(phone, start):
    page, root, requests = phone
    page.goto(root + SQL + "#" + TASKS[start]["id"])
    expect(page.locator("h1")).to_have_text("SQL from zero")
    expect(page.locator("#offline")).to_contain_text("15 MB")
    assert not any("/runtime/" in url for url in requests)
    assert len(TASKS) == len(RIGHT) == len(WRONG) == 20
    for offset, task in enumerate(TASKS[start : start + 5]):
        slug = task["id"]
        if offset:
            page.locator("#next").tap()
        expect(page.locator("#choose")).to_have_value(slug)
        expect(page.locator("#editor")).to_have_value(task["starter"])
        expect(page.locator("#answer")).to_be_hidden()
        expect(page.locator("#schema table")).to_have_count([1, 3, 4, 4][start // 5])
        assert len(set(RIGHT[slug])) >= 3 and len(set(WRONG[slug])) >= 3
        for wrong in WRONG[slug]:
            text = run(page, wrong).inner_text()
            assert any(
                word in text.lower()
                for word in [
                    "column",
                    "missing row",
                    "extra row",
                    "order",
                    "index",
                    "explain query plan",
                ]
            ), (slug, wrong, text)
        expect(page.locator("#count")).to_have_text(f"{offset} of 20 done")
        page.locator("#answer summary").tap()
        expect(page.locator("#answer pre")).to_have_text(task["solution"])
        for code in [task["solution"], *RIGHT[slug]]:
            correct(page, code)
        expect(page.locator("#count")).to_have_text(f"{offset+1} of 20 done")
        expect(page.locator("#results table").first).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if task.get("write") or task.get("index"):
            expect(page.locator("#results caption").first).to_contain_text(
                "before rollback" if task.get("write") else "Index"
            )
        if task.get("index"):
            expect(page.locator("#results table")).to_have_count(3)
            expect(page.locator("#results table").nth(1)).to_contain_text("SCAN")
            expect(page.locator("#results table").last).to_contain_text("SEARCH")
        if task.get("plan"):
            expect(page.locator("#results table")).to_have_count(2)
            expect(page.locator("#results table").last).to_contain_text("SCAN")


def test_transaction_reset_and_safety(phone):
    page, root, _ = phone
    page.goto(root + SQL + "#insert-part")
    # Each preview can use the same primary key. A prior write never leaks through.
    correct(page, TASKS[16]["solution"])
    expect(page.locator("#results tbody tr")).to_have_count(6)
    for code in [
        "COMMIT",
        "DROP TABLE parts",
        "INSERT INTO parts VALUES(9,99,'Grip',7)",
        "INSERT INTO parts VALUES(6,3,'Grip',7); DELETE FROM parts;",
    ]:
        expect(run(page, code)).to_have_class("error")
    correct(page, TASKS[16]["solution"])
    page.locator("#choose").select_option("parts-used")
    correct(page, TASKS[10]["solution"])
    expect(page.locator("#results tbody tr")).to_have_count(5)
    expect(run(page, "SELECT '<b>text</b>'")).to_have_class("error")
    expect(page.locator("#results td")).to_have_text("<b>text</b>")
    expect(page.locator("#results b")).to_have_count(0)


def test_sql_offline_and_stop(phone):
    page, root, _ = phone
    page.goto(root + "practice/index.html")
    page.locator("#switch").tap()
    # Both paths have an editor. Wait for navigation before targeting the new one.
    page.wait_for_url(root + SQL)
    expect(page.locator("h1")).to_have_text("SQL from zero")
    editor = page.get_by_role("textbox", name="SQL · SQLite")
    query = "WITH RECURSIVE n(x) AS (VALUES(0) UNION ALL SELECT x+1 FROM n) SELECT sum(x) FROM n"
    editor.fill(query)
    expect(editor).to_have_value(query)
    page.locator("#run").tap()
    expect(page.locator("#feedback")).to_contain_text("Running.", timeout=65000)
    page.locator("#theme").tap()
    expect(page.locator("html")).to_have_class("light")
    page.locator("#stop").tap()
    expect(page.locator("#feedback")).to_contain_text("Query stopped")
    correct(page, "SELECT name FROM customers")
    expect(page.locator("#offline")).to_contain_text("Ready offline", timeout=15000)
    page.locator("#choose").select_option("all-bikes")
    page.context.set_offline(True)
    page.reload()
    correct(page, TASKS[11]["solution"])
    expect(page.locator("#results table")).to_contain_text("Wave")
    page.locator("#switch").tap()
    expect(page.locator("#count")).to_have_text("0 of 30 done")


def test_sql_two_tabs(phone):
    page, root, _ = phone
    page.goto(root + SQL)
    other = page.context.new_page()
    other.goto(root + SQL + "#areas")
    correct(page, TASKS[0]["solution"])
    expect(other.locator("#count")).to_have_text("1 of 20 done")
    correct(other, TASKS[1]["solution"])
    expect(page.locator("#count")).to_have_text("2 of 20 done")
    page.reload()
    expect(page.locator("#count")).to_have_text("2 of 20 done")
    page.locator("#clear").tap()
    page.get_by_role("button", name="Cancel").tap()
    expect(page.locator("#count")).to_have_text("2 of 20 done")
    page.locator("#clear").tap()
    page.get_by_role("button", name="Clear progress").tap()
    page.reload()
    expect(page.locator("#count")).to_have_text("0 of 20 done")
    expect(other.locator("#count")).to_have_text("0 of 20 done")


def test_sqlite_teaching_examples(phone):
    """Verify the edge cases explained to learners against Pyodide's actual SQLite."""
    page, root, _ = phone
    page.goto(root + SQL + "#names")

    def query(code):
        page.locator("#editor").fill(code)
        page.locator("#run").press("Enter")
        expect(page.locator("#stop")).to_be_hidden(timeout=65000)
        assert page.locator("#results table").count(), page.locator(
            "#feedback"
        ).inner_text()
        return page.locator("#results tbody tr").evaluate_all(
            "rows => rows.map(row => Array.from(row.cells, c => c.textContent))"
        )

    # Missing and empty values, comparison with NULL and duplicate elimination.
    assert query("SELECT NULL, '', NULL = NULL, NULL IS NULL") == [
        ["NULL", "''", "NULL", "1"]
    ]
    assert query(
        "SELECT count(*), count(note), count(DISTINCT area) FROM customers"
    ) == [["5", "3", "3"]]
    assert query("SELECT name FROM customers WHERE note = NULL") == []
    page.locator("#choose").select_option("areas")
    expect(run(page, WRONG["areas"][0])).to_contain_text("Missing row")
    page.locator("#choose").select_option("last-two")
    expect(run(page, WRONG["last-two"][1])).to_contain_text("Check the order")
    page.locator("#choose").select_option("all-bikes")
    assert query(
        "SELECT model, count(*), count(v.id) FROM bikes b LEFT JOIN visits v ON b.id=v.bike_id WHERE model='Wave' GROUP BY model"
    ) == [["Wave", "1", "0"]]
    assert query("SELECT avg(fee), sum(fee) FROM visits") == [["18", "126"]]
    page.locator("#choose").select_option("running")
    assert query(TASKS[15]["solution"]) == [
        [str(i), str(n)] for i, n in enumerate([12, 42, 60, 72, 82, 112, 126], 1)
    ]
    expect(
        run(page, "SELECT zeroblob(4096) FROM customers, visits, parts LIMIT 70")
    ).to_contain_text("too large")
    # Don't press Stop here: the SQLite progress callback must interrupt this independently.
    expect(
        run(
            page,
            "WITH RECURSIVE n(x) AS (VALUES(0) UNION ALL SELECT x+1 FROM n) SELECT sum(x) FROM n",
        )
    ).to_contain_text("Stopped after 4 seconds")
    correct(page, TASKS[15]["solution"])
