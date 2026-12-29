"""Compare the Rust core's facts (`gnost._core`) with the Python extractor on folders of Python files.

Usage: python scripts/rust_facts_parity.py DIR [DIR ...] [--limit N] [--style]. Prints the files whose
facts differ, and the time each side took. Needs the core (`maturin develop --release` at the repo root).
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any

from gnost.facts import PythonFactsExtractor
from gnost.facts.native import read_native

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


def _symbols(symbols: Any) -> Any:
    """The call-graph symbols as plain values, with the order of every dict."""
    if symbols is None:
        return None
    return {
        "functions": [
            (
                q,
                f.file,
                f.qualname,
                f.line,
                [(c.kind, c.base, c.name, c.line) for c in f.calls],
            )
            for q, f in symbols.functions.items()
        ],
        "classes": list(symbols.classes.items()),
        "imports": list(symbols.imports.items()),
    }


def describe(facts: Any, style: bool) -> dict[str, Any]:
    """The facts the core reads, as plain values (ImportEdge has no equality)."""
    signals = facts.signals
    return {
        "has_error": facts.has_error,
        "loc": facts.loc,
        "generated": getattr(facts, "generated", None),
        "complexity": facts.estimated_complexity,
        "imports": [
            (e.target, tuple(e.names), e.level, e.deferred) for e in facts.imports
        ],
        "entry_reasons": tuple(facts.entry_reasons),
        "imported": sorted(signals.imported) if signals else None,
        "called": sorted(signals.called) if signals else None,
        "symbols": _symbols(facts.symbols),
        "routes": facts.routes,
        "measures": (facts.measures.complexity, facts.measures.silent_handlers)
        if facts.measures
        else None,
        "style": facts.style.to_dict() if style and facts.style else None,
    }


def main() -> int:
    """Read every file with both sides, print the differences and the timings."""
    parser = argparse.ArgumentParser()
    parser.add_argument("roots", nargs="+")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument(
        "--style", action="store_true", help="compare the style counts too"
    )
    args = parser.parse_args()
    try:
        from gnost import _core
    except ImportError:
        print(
            "the Rust core is not built: run `maturin develop --release` at the repo root",
            file=sys.stderr,
        )
        return 2
    paths = python_files(args.roots)[: args.limit or None]
    texts = {p: Path(p).read_text(encoding="utf-8", errors="ignore") for p in paths}

    started = time.perf_counter()
    extractor = PythonFactsExtractor(style=args.style)
    expected = {p: describe(extractor.extract(p, texts[p]), args.style) for p in paths}
    python_seconds = time.perf_counter() - started

    started = time.perf_counter()
    found = read_native(_core, paths, args.style)
    rust_seconds = time.perf_counter() - started

    different = 0
    for path in paths:
        got = describe(found[path], args.style)
        if got["has_error"] != expected[path]["has_error"]:
            different += 1
            print(
                f"DIFFERENT {path}: has_error python={expected[path]['has_error']} rust={got['has_error']}"
            )
            continue
        wrong = [k for k in got if got[k] != expected[path][k]]
        if wrong:
            different += 1
            print(f"DIFFERENT {path}: {', '.join(wrong)}")
            for key in wrong[:2]:
                print(
                    f"    {key}: python {expected[path][key]!r:.200} rust {got[key]!r:.200}"
                )
    print(
        f"{len(paths)} files, {different} different; python {python_seconds:.2f}s (parse and read), "
        f"rust {rust_seconds:.2f}s ({python_seconds / rust_seconds:.0f}x)"
    )
    return 1 if different else 0


if __name__ == "__main__":
    raise SystemExit(main())
