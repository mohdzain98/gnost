"""Compare the Rust style counts (`gnost._core`) with the Python ones on a folder of Python files.

Usage: python scripts/rust_style_parity.py DIR [DIR ...] [--limit N]. Prints the files whose counts
differ and the time each side took. Needs the core (`maturin develop --release` at the repo root).
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import ast

from gnost.facts import PythonFactsExtractor
from gnost.facts.style import read_style
from gnost.facts.text import count_lines

SKIP = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    "build",
    "dist",
    ".cache",
}


def python_files(roots: list[str]) -> list[str]:
    """Every .py file under the folders, without the usual build and environment folders."""
    found = []
    for root in roots:
        for path in sorted(Path(root).rglob("*.py")):
            if not SKIP & set(path.relative_to(root).parts):
                found.append(str(path))
    return found


def main() -> int:
    """Run both readers, print the differences and the timings."""
    parser = argparse.ArgumentParser()
    parser.add_argument("roots", nargs="+")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    try:
        from gnost import _core as gnost_core
    except ImportError:
        print(
            "the Rust core is not built: run `maturin develop --release` at the repo root",
            file=sys.stderr,
        )
        return 2
    paths = python_files(args.roots)[: args.limit or None]
    extractor = PythonFactsExtractor(style=True)

    started = time.perf_counter()
    expected = {}
    for path in paths:
        text = Path(path).read_text(encoding="utf-8", errors="ignore")
        facts = extractor.extract(path, text)
        expected[path] = (facts.has_error, facts.style.to_dict() if facts.style else {})
    python_seconds = time.perf_counter() - started

    started = time.perf_counter()  # the same job as Rust's, without the other facts
    for path in paths:
        text = Path(path).read_text(encoding="utf-8", errors="ignore")
        try:
            read_style(ast.parse(text), count_lines(text))
        except (SyntaxError, ValueError):
            pass
    style_seconds = time.perf_counter() - started

    started = time.perf_counter()
    results = gnost_core.extract(paths, True)
    rust_seconds = time.perf_counter() - started

    different = 0
    for path, rust_error, _, rust_groups in results:
        python_error, python_groups = expected[path]
        groups = {
            g: dict(sorted(o.items())) for g, o in sorted((rust_groups or {}).items())
        }
        if python_error != rust_error or (not python_error and python_groups != groups):
            different += 1
            print(
                f"DIFFERENT {path} (python error={python_error}, rust error={rust_error})"
            )
            if not python_error and not rust_error:
                for group in sorted(set(python_groups) | set(groups)):
                    if python_groups.get(group) != groups.get(group):
                        print(
                            f"    {group}: python {python_groups.get(group)} rust {groups.get(group)}"
                        )
    print(
        f"{len(paths)} files, {different} different; all python facts {python_seconds:.2f}s, "
        f"python style only {style_seconds:.2f}s, rust {rust_seconds:.2f}s "
        f"({style_seconds / rust_seconds:.0f}x on the same job)"
    )
    return 1 if different else 0


if __name__ == "__main__":
    sys.exit(main())
