"""Print reproducible counts for the published notebook and exercise paths."""

import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def overview():
    paths = re.findall(r"(?:file|root): (\S+)", (ROOT / "_toc.yml").read_text())
    notebooks = [p for p in paths if (ROOT / (p + ".ipynb")).is_file()]
    source = (ROOT / "practice/exercises.js").read_text()
    exercises = json.loads(source.split("=", 1)[1].strip().removesuffix(";"))
    assert len({e["id"] for e in exercises}) == len(exercises)
    sql_source = (ROOT / "practice/sql.js").read_text()
    sql = json.loads(
        sql_source.split("const sqlExercises = ")[1].strip().removesuffix(";")
    )
    assert len({e["id"] for e in sql}) == len(sql)
    return (
        f"The book links to **{len(set(notebooks))} notebooks** and offers "
        f"**{len(exercises)} Python exercises** and **{len(sql)} SQL exercises**.\n\n"
        "Run `python scripts/count_content.py` to count the notebooks in the table of contents "
        "and the exercises on the practice page."
    )


if __name__ == "__main__":
    print(overview())
