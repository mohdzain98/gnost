"""Fetch the public, pinned folders of real code that the core benchmark runs on.

Every version is pinned, so the same folders can be rebuilt on macOS, Linux and Windows. Each folder is
made a git repository of its own (GNOST analyses the repository above a folder). Needs git, pip and npm.
Usage: python scripts/benchmark_corpora.py DEST   (prints one NAME=FOLDER line for each, for the harness)
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
PY_PACKAGES = ("django==5.1.4", "sqlalchemy==2.0.36", "sympy==1.13.3", "pytest==8.3.4")
NPM_PACKAGES = (
    "typescript@5.7.2",
    "rxjs@7.8.1",
    "lodash-es@4.17.21",
    "three@0.170.0",
    "zod@3.24.1",
    "@types/node@22.10.2",
)
JAVA_REPO = ("https://github.com/google/guava", "v33.3.1")
Runner = Callable[[List[str], Path], None]


@dataclass(frozen=True)
class Corpus:
    """One benchmark folder: its name and what it holds."""

    name: str
    about: str


CORPORA = (
    Corpus("py-small", "this repository's gnost package"),
    Corpus("py-large", "pinned Python packages: " + ", ".join(PY_PACKAGES)),
    Corpus("jsts", "pinned npm packages: " + ", ".join(NPM_PACKAGES)),
    Corpus("java", "guava " + JAVA_REPO[1]),
)


def run(cmd: List[str], cwd: Path) -> None:
    """Run one command in cwd; a failure stops the build."""
    subprocess.run(cmd, cwd=cwd, check=True, stdout=subprocess.DEVNULL)


def remove_tree(folder: Path) -> None:
    """Delete a folder, also its read-only files (git's pack files are, on Windows); None is fine."""
    if not folder.exists():
        return

    def writable(function: Callable[[str], object], path: str, *_: object) -> None:
        for target in (path, os.path.dirname(path)):  # a read-only file, or its folder
            os.chmod(target, stat.S_IRWXU)
        function(path)

    if sys.version_info >= (3, 12):
        shutil.rmtree(folder, onexc=writable)
    else:
        shutil.rmtree(folder, onerror=writable)


class CorpusBuilder:
    """Builds each corpus under one destination folder, skipping the ones already there."""

    def __init__(self, dest: Path, repo: Path = ROOT, runner: Runner = run) -> None:
        self.dest = dest
        self.repo = repo
        self.run = runner

    def build(self, corpus: Corpus) -> Path:
        """Return the folder of a corpus, building it first when it is missing."""
        folder = self.dest / corpus.name
        if not folder.exists():
            folder.parent.mkdir(parents=True, exist_ok=True)
            try:
                getattr(self, "_" + corpus.name.replace("-", "_"))(folder)
                self.run(["git", "init", "-q"], folder)
            except BaseException:
                remove_tree(folder)  # never leave a half-built corpus
                raise
        return folder

    def _py_small(self, folder: Path) -> None:
        shutil.copytree(
            self.repo / "gnost",
            folder,
            ignore=shutil.ignore_patterns("__pycache__", "*.so"),
        )

    def _py_large(self, folder: Path) -> None:
        folder.mkdir()
        cmd = [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--no-deps",
            "--no-compile",
            "--target",
            str(folder),
        ]
        self.run(cmd + list(PY_PACKAGES), self.dest)

    def _jsts(self, folder: Path) -> None:
        folder.mkdir()
        with tempfile.TemporaryDirectory() as tmp:
            for (
                spec
            ) in NPM_PACKAGES:  # `npm pack` fetches one package, never its dependencies
                self.run(
                    [shutil.which("npm") or "npm", "pack", spec, "--silent"], Path(tmp)
                )  # npm.cmd on Windows
            for archive in sorted(Path(tmp).glob("*.tgz")):
                target = folder / archive.name.removesuffix(".tgz")
                with tarfile.open(archive) as tar:
                    tar.extractall(
                        target, filter="data"
                    )  # downloaded: refuse paths outside target

    def _java(self, folder: Path) -> None:
        url, tag = JAVA_REPO
        self.run(
            [
                "git",
                "-c",
                "advice.detachedHead=false",
                "clone",
                "-q",
                "--depth",
                "1",
                "--branch",
                tag,
                url,
                str(folder),
            ],
            self.dest,
        )
        remove_tree(folder / ".git")  # the benchmark's own repository replaces it


def count_files(folder: Path) -> Tuple[int, int]:
    """Count the source files (Python, JavaScript and TypeScript, Java) and all files of a folder."""
    kinds = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".java"}
    files = [p for p in folder.rglob("*") if p.is_file() and ".git" not in p.parts]
    return sum(p.suffix in kinds for p in files), len(files)


def main(argv: List[str]) -> int:
    """Build every corpus under argv[1] and print NAME=FOLDER for each."""
    if len(argv) != 2:
        print(__doc__)
        return 2
    builder = CorpusBuilder(Path(argv[1]).resolve())
    for corpus in CORPORA:
        folder = builder.build(corpus)
        sources, total = count_files(folder)
        print(f"{corpus.name}={folder}", flush=True)
        print(
            f"# {corpus.about}: {sources} source files, {total} files", file=sys.stderr
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
