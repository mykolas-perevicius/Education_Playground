"""Publish the standalone practice page and a pinned, same-origin Pyodide runtime."""

import hashlib
import io
import json
from pathlib import Path
import shutil
import tarfile
from urllib.request import urlopen

URL = "https://registry.npmjs.org/pyodide/-/pyodide-0.27.7.tgz"
SHA256 = "89d5d952675eb08e11286e52c7238f1248ce71726e896db9703e73bef23dc343"
FILES = (
    "pyodide.js",
    "pyodide.asm.js",
    "pyodide.asm.wasm",
    "pyodide-lock.json",
    "python_stdlib.zip",
)


def publish(app, exception):
    if exception or app.builder.format != "html":
        return
    copy_practice(Path(app.srcdir), Path(app.outdir), Path(app.doctreedir))


def copy_practice(root, output, cache):
    target = output / "practice"
    shutil.copytree(
        root / "practice",
        target,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    runtime = target / "runtime"
    runtime.mkdir(exist_ok=True)
    archive = cache / "pyodide-0.27.7.tgz"
    if not archive.exists():
        with urlopen(URL, timeout=60) as response:
            archive.write_bytes(response.read())
    data = archive.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        archive.unlink()
        raise ValueError("Unexpected Pyodide package checksum")
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as package:
        for name in FILES:
            (runtime / name).write_bytes(package.extractfile("package/" + name).read())

    # sqlite3 is an optional CPython module in the pinned Pyodide distribution.
    package = json.loads((runtime / "pyodide-lock.json").read_text())["packages"][
        "sqlite3"
    ]
    wheel = cache / package["file_name"]
    if not wheel.exists():
        with urlopen(
            f"https://cdn.jsdelivr.net/pyodide/v0.27.7/full/{wheel.name}", timeout=60
        ) as response:
            wheel.write_bytes(response.read())
    if hashlib.sha256(wheel.read_bytes()).hexdigest() != package["sha256"]:
        wheel.unlink()
        raise ValueError("Unexpected Pyodide sqlite3 checksum")
    shutil.copyfile(wheel, runtime / wheel.name)

    index = target / "index.html"
    index.write_text(index.read_text().replace('data-built="no"', 'data-built="yes"'))
    # Change the service worker on every change to the practice bundle.
    digest = hashlib.sha256(SHA256.encode())
    for path in sorted((root / "practice").iterdir()):
        if path.is_file():
            digest.update(path.read_bytes())
    sw = target / "sw.js"
    sw.write_text(
        sw.read_text()
        .replace("BUILD_ID", digest.hexdigest()[:16])
        .replace("SQLITE_WHEEL", wheel.name)
    )


def setup(app):
    app.connect("build-finished", publish)
