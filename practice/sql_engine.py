"""SQLite grading in Pyodide. All comparisons happen before conversion to JSON."""

from collections import Counter
from contextlib import closing
import json
import math
import re
import sqlite3 as sql
import time


def seed(db, tables, plan):
    db.execute("PRAGMA foreign_keys = ON")
    for name, table in tables.items():
        fields = ", ".join(f"{k} {t}" for k, t in zip(table["columns"], table["types"]))
        db.execute(f"CREATE TABLE {name} ({fields})")
        params = ", ".join("?" for _ in table["columns"])
        db.executemany(f"INSERT INTO {name} VALUES ({params})", table["rows"])
    if plan:
        db.execute("CREATE INDEX by_bike ON visits(bike_id)")


def permissions(task):
    # Deny attachment, pragmas, transaction control and schema changes by default.
    allowed = {
        sql.SQLITE_SELECT,
        sql.SQLITE_READ,
        sql.SQLITE_FUNCTION,
        sql.SQLITE_RECURSIVE,
    }
    if task.get("index"):
        allowed.update((sql.SQLITE_CREATE_INDEX, sql.SQLITE_REINDEX))

    def authorize(action, table, column, database, trigger):
        if action in allowed:
            return sql.SQLITE_OK
        if (
            task.get("index")
            and action == sql.SQLITE_INSERT
            and table == "sqlite_master"
        ):
            return sql.SQLITE_OK
        if task.get("write") == table and table:
            if action == (sql.SQLITE_INSERT if table == "parts" else sql.SQLITE_UPDATE):
                return sql.SQLITE_OK
        return sql.SQLITE_DENY

    return authorize


def display(value):
    if isinstance(value, bytes):
        return "BLOB " + value[:32].hex()
    if isinstance(value, str):
        return value[:240] + ("…" if len(value) > 240 else "")
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, int) and abs(value) > 2**53 - 1:
        return str(value)
    return value


def grid(cursor):
    if not cursor.description:
        raise ValueError("Run a query that returns rows.")
    columns = [field[0] for field in cursor.description]
    rows = []
    # Bound the entire result as well as individual SQLite values. A short
    # cartesian product can otherwise produce a large allocation in Wasm.
    remaining = 256 * 1024
    for row in cursor:
        remaining -= sum(len(v) for v in row if isinstance(v, (str, bytes)))
        if remaining < 0 or len(rows) >= 100:
            raise ValueError(
                "The result is too large. Use shorter values and at most 100 rows."
            )
        rows.append(row)
    return columns, rows


def table(result):
    columns, rows = result
    return {"columns": columns, "rows": [[display(v) for v in row] for row in rows]}


def describe(row):
    return "(" + ", ".join("NULL" if x is None else repr(display(x)) for x in row) + ")"


def difference(actual, expected, ordered):
    names, rows = actual
    labels, wanted = expected
    if len(names) != len(labels):
        return (
            f"Wrong column count. Expected {len(labels)} ({', '.join(labels)}), "
            f"got {len(names)} ({', '.join(names)})."
        )
    # Compare bags, retaining duplicates, NULLs and SQLite value types. Ignore aliases.
    missing = Counter(wanted) - Counter(rows)
    extra = Counter(rows) - Counter(wanted)
    if missing or extra:
        notes = []
        if len(rows) == len(wanted):
            for i, label in enumerate(labels):
                if Counter(r[i] for r in rows) != Counter(r[i] for r in wanted):
                    notes.append(f"Check column {i + 1} ({label}).")
                    break
        for title, bag in (("Missing", missing), ("Extra", extra)):
            if bag:
                row = next(iter(bag))
                copies = f" × {bag[row]}" if bag[row] > 1 else ""
                notes.append(f"{title} row {describe(row)}{copies}.")
        return " ".join(notes)
    if ordered:
        for i, (got, need) in enumerate(zip(rows, wanted), 1):
            if got != need:
                return f"Check the order. At row {i} expected {describe(need)}, got {describe(got)}."
    return ""


# Skip whitespace and comments one token at a time. Do not rewrite the query
# itself: quoted text, CTEs and trailing comments must reach SQLite intact.
TRIVIA = re.compile(r"\s+|--[^\n]*|/\*.*?\*/", re.S)


def explained_query(code):
    offset = 0
    for keyword in ("EXPLAIN", "QUERY", "PLAN"):
        while token := TRIVIA.match(code, offset):
            offset = token.end()
        if code[offset : offset + len(keyword)].upper() != keyword:
            raise ValueError(
                "Start with EXPLAIN QUERY PLAN so you can see SQLite's strategy."
            )
        offset += len(keyword)
        if offset < len(code) and (code[offset].isalnum() or code[offset] in "_$"):
            raise ValueError("Separate the three words EXPLAIN QUERY PLAN with spaces.")
    return code[offset:]


def evaluate(db, task, code):
    mutation = task.get("write")
    plan = task.get("plan")
    if len(code) > 16384:
        raise ValueError("Shorten your statement to 16 KB or less.")
    if plan:
        code = explained_query(code)
    if task.get("index"):
        lookup = "EXPLAIN QUERY PLAN SELECT id FROM visits WHERE bike_id = 1"
        before = table(grid(db.execute(lookup)))
        db.set_authorizer(permissions(task))
        db.execute(code)
        db.set_authorizer(None)
        indexes = db.execute("PRAGMA index_list(visits)").fetchall()
        if len(indexes) != 1:
            raise ValueError("Create one index on visits. Check the table after ON.")
        _, name, unique, _, partial = indexes[0]
        info = grid(
            db.execute(
                "SELECT name AS column_name FROM pragma_index_info(?) ORDER BY seqno",
                (name,),
            )
        )
        issue = difference(info, (["column_name"], [("bike_id",)]), False)
        if unique or partial:
            issue = "Use a non-unique index covering all rows, without a WHERE clause."
        return {
            "grid": table(info),
            "issue": issue,
            "indexName": name,
            "before": before,
            "plan": table(grid(db.execute(lookup))),
        }

    reference = task["solution"]
    if plan:
        reference = explained_query(reference)
    if mutation:
        preview = f"SELECT * FROM {mutation} ORDER BY id"
        db.execute("SAVEPOINT reference")
        db.execute(reference)
        expected = grid(db.execute(preview))
        db.execute("ROLLBACK TO reference")
        db.execute("RELEASE reference")
    else:
        expected = grid(db.execute(reference))

    db.set_authorizer(permissions(task))
    result = {}
    if plan:
        result["plan"] = table(grid(db.execute("EXPLAIN QUERY PLAN " + code)))
    cursor = db.execute(code)
    if mutation:
        cursor.close()
        cursor = db.execute(preview)
    actual = grid(cursor)
    result.update(
        grid=table(actual), issue=difference(actual, expected, task.get("ordered"))
    )
    return result


def run_sql(payload):
    task, code, tables = payload["task"], payload["code"], payload["tables"]
    with closing(sql.connect(":memory:", isolation_level=None)) as db:
        seed(db, tables, task.get("plan"))
        db.execute("PRAGMA max_page_count = 128")
        db.execute("PRAGMA temp_store = MEMORY")
        db.setlimit(sql.SQLITE_LIMIT_LENGTH, 65536)
        db.setlimit(sql.SQLITE_LIMIT_COLUMN, 32)
        db.setlimit(sql.SQLITE_LIMIT_SQL_LENGTH, 16384)
        db.setlimit(sql.SQLITE_LIMIT_ATTACHED, 0)
        db.setlimit(sql.SQLITE_LIMIT_VDBE_OP, 50000)
        db.execute("BEGIN")
        deadline = time.monotonic() + 4
        db.set_progress_handler(lambda: time.monotonic() >= deadline, 1000)
        try:
            result = evaluate(db, task, code)
        except (sql.Error, ValueError, OverflowError, MemoryError) as exc:
            message = str(exc) or "Query too large."
            if message == "interrupted":
                message = "Stopped after 4 seconds. Check your joins or recursion."
            elif message == "not authorized":
                message = "Use only the operation for this exercise. Run handles the transaction."
            elif "no such column" in message or "no such table" in message:
                message += ". Check the names in the shop tables above."
            elif "syntax error" in message or "incomplete input" in message:
                message += ". Check the order of clauses, commas and quotes."
            elif "UNIQUE constraint failed" in message:
                message += ". That key already appears in the table."
            elif "FOREIGN KEY constraint failed" in message:
                message += ". Use an ID that exists in the linked table."
            return {"error": message}
        finally:
            db.set_progress_handler(None, 0)
            db.set_authorizer(None)
            if db.in_transaction:
                db.rollback()
        if task.get("write") or task.get("index"):
            result["rolledBack"] = True
        return result
