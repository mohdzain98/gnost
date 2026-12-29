"""Reading a repository for `gnost learn`: style counts of its code files and its GNOST score.

Python is read by the Python readers or the Rust core; JavaScript and TypeScript only by the core.
Files are only parsed, never imported or run. A file that does not parse, and generated
files, are left out of the counts.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path

from gnost.facts import FactsStore, PythonFactsExtractor, StyleCounts, merge_counts
from gnost.facts.native import NativeSources, load_core
from gnost.scanner.filters import is_gitignored, load_gitignore
from gnost.utils.layout import OutputLayout

ES_SUFFIXES = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts")


def read_counts(files: Sequence[str], root: Path) -> tuple[StyleCounts, int]:
    """The summed style counts and the number of files they come from."""
    parts = read_parts(files, root)
    return merge_counts(counts for _, counts in parts), len(parts)


def read_parts(files: Sequence[str], root: Path) -> list[tuple[str, StyleCounts]]:
    """The style counts of each readable file, by path.

    Files the repository's .gitignore covers (a `build/lib` copy, say) are not counted twice.
    """
    store = FactsStore([PythonFactsExtractor(style=True)])
    ignored = load_gitignore(str(root))
    parts: list[tuple[str, StyleCounts]] = []
    counted = [p for p in files if not is_gitignored(p, str(root), ignored)]
    store.prefetch(counted, want_style=True)
    for path in counted:
        facts = store.get(path)
        if facts is not None and facts.style is not None and not facts.generated:
            parts.append((path, facts.style))
    return parts + _read_es_parts(counted)


def es_files(files: Sequence[str]) -> list[str]:
    """The JavaScript and TypeScript files among the paths (declaration files are not code)."""
    return [p for p in files if p.endswith(ES_SUFFIXES) and not p.endswith(".d.ts")]


def core_reads_es() -> bool:
    """True when the Rust core is in use, the only reader of JavaScript and TypeScript style."""
    return load_core() is not None


def _read_es_parts(files: Sequence[str]) -> list[tuple[str, StyleCounts]]:
    """The style counts of the JS and TS files; none when the core is not in use."""
    paths = es_files(files)
    sources = NativeSources()
    sources.prefetch(paths, want_style=True)
    parts = []
    for path in paths:
        found = sources.get(path)
        if found is not None and found.style is not None and not found.generated:
            parts.append((path, found.style))
    return parts


def read_score(root: Path, output_dir: str | None = None) -> float | None:
    """The final score of the last `gnost analyze -o`, or None when there is none."""
    path = Path(OutputLayout(str(root), output_dir).analysis_json)
    try:
        score = json.loads(path.read_text(encoding="utf-8"))["summary"]["final_score"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    ok = isinstance(score, (int, float)) and not isinstance(score, bool)
    return float(score) if ok and 0 <= score <= 10 else None
