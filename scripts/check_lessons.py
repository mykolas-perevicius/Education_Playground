"""Run the fast lessons in isolated working directories without saving outputs."""

from pathlib import Path
import subprocess
import sys
import tempfile

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
ANSWERS = {
    "3_string_manipulation.py": "Test\nLearner\n20\nExample\nTest\nLearner\n",
    "4_basic_math.py": "50000\n",
}


def check_script(path):
    with tempfile.TemporaryDirectory() as work:
        for answers in {ANSWERS.get(path.name, ""), ""}:
            result = subprocess.run(
                [sys.executable, str(path)], cwd=work, input=answers,
                stdout=subprocess.PIPE, text=True, check=True, timeout=10,
            )
            if path.name.endswith("todo.py") and "TODO" not in result.stdout:
                raise RuntimeError(f"Missing exercise instructions in {path.name}")


def main():
    for script in sorted((ROOT / "beginner_scripts").glob("*.py")):
        print(script.name, flush=True)
        check_script(script)

    patterns = [
        "00_*.ipynb", "easy/*.ipynb", "medium/0[1236]_*.ipynb",
        "hard/0[12]_*.ipynb", "solutions/easy_solutions.ipynb",
        "tools/0[13458]_*.ipynb", "tools/10_*.ipynb",
    ]
    for pattern in patterns:
        for path in sorted(ROOT.glob(pattern)):
            print(path.name, flush=True)
            with tempfile.TemporaryDirectory() as work:
                notebook = nbformat.read(path, as_version=4)
                NotebookClient(notebook, kernel_name="python3", timeout=60).execute(cwd=work)


if __name__ == "__main__":
    main()
