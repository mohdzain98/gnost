"""Compare the Rust core with the JavaScript, TypeScript and Java adapters on folders of real code.

Usage: python scripts/rust_source_parity.py DIR [DIR ...] [--limit N]. Prints the files whose imports or
entry reasons differ, and the time each side took. Needs the core (`maturin develop --release`).
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from gnost.languages.base import LanguageAdapter
from gnost.languages.java import JavaAdapter
from gnost.languages.javascript import JavaScriptAdapter
from gnost.languages.typescript import TypeScriptAdapter

SKIP = {".git", "__pycache__"}


def adapters() -> list[LanguageAdapter]:
    """One adapter per language, each with its extensions."""
    return [JavaScriptAdapter(), TypeScriptAdapter(), JavaAdapter()]


def files_of(roots: list[str], adapter: LanguageAdapter) -> list[str]:
    """The files under the folders with one of the adapter's extensions."""
    found = []
    for root in roots:
        for path in sorted(Path(root).rglob("*")):
            if (
                path.is_file()
                and path.suffix in adapter.extensions
                and not SKIP & set(path.relative_to(root).parts)
            ):
                found.append(str(path))
    return found


def read(adapter: LanguageAdapter, path: str) -> object:
    """Imports and entry reasons of one file as the adapter reports them."""
    content = Path(path).read_text(encoding="utf-8", errors="ignore")
    imports = [(e.target, e.deferred) for e in adapter.detect_imports(path, content)]
    entries = [e.reason for e in adapter.detect_entry_points([path])]
    return imports, entries


def main() -> int:
    """Read every file both ways and print the differences."""
    parser = argparse.ArgumentParser()
    parser.add_argument("roots", nargs="+")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    different = total = 0
    for adapter in adapters():
        paths = files_of(args.roots, adapter)
        if args.limit:
            paths = paths[: args.limit]
        started = time.perf_counter()
        expected = [read(adapter, p) for p in paths]
        python_time = time.perf_counter() - started
        started = time.perf_counter()
        adapter.prefetch(paths)  # type: ignore[attr-defined]
        got = [read(adapter, p) for p in paths]
        rust_time = time.perf_counter() - started
        for path, a, b in zip(paths, expected, got):
            if a != b:
                different += 1
                print(f"DIFFERENT {path}\n  python {a}\n  rust   {b}")
        total += len(paths)
        print(
            f"{adapter.name}: {len(paths)} files; python {python_time:.2f}s, rust {rust_time:.2f}s"
        )
    print(f"{total} files, {different} different")
    return 1 if different else 0


if __name__ == "__main__":
    sys.exit(main())
