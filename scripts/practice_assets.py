"""Publish the standalone practice page and a pinned, same-origin Pyodide runtime."""

import hashlib
import io
from pathlib import Path
import shutil
import tarfile
from urllib.request import urlopen

URL = "https://registry.npmjs.org/pyodide/-/pyodide-0.27.7.tgz"
SHA256 = "89d5d952675eb08e11286e52c7238f1248ce71726e896db9703e73bef23dc343"
FILES = ("pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm",
         "pyodide-lock.json", "python_stdlib.zip")


def publish(app, exception):
    if exception or app.builder.format != "html":
        return
    target = Path(app.outdir) / "practice"
    shutil.copytree(Path(app.srcdir) / "practice", target, dirs_exist_ok=True)
    runtime = target / "runtime"
    runtime.mkdir(exist_ok=True)
    archive = Path(app.doctreedir) / "pyodide-0.27.7.tgz"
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


def setup(app):
    app.connect("build-finished", publish)
