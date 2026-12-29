"""The facts store: reads each Python file once with the Rust core and hands the same facts to every consumer.

The scanner owns one store and puts it on the `ScanResult`, so the adapters, the route
finder, the call graph and the caution scorer all share it.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from gnost.facts.models import FileFacts
from gnost.facts.native import NativeFacts, load_core, read_native

PYTHON_SUFFIX = ".py"


class FactsStore:
    """Caches `FileFacts` by path; every file is read from disk by the core.

    A file the scan did not prefetch is read on its first `get`. `style` also counts the style
    choices (`gnost learn`).
    """

    def __init__(self, style: bool = False) -> None:
        self._style = style
        self._native: dict[str, NativeFacts] = {}
        self._cache: dict[str, FileFacts] = {}

    def handles(self, path: str) -> bool:
        """True for the files the store reads (Python)."""
        return Path(path).suffix == PYTHON_SUFFIX

    def prefetch(self, paths: Sequence[str]) -> None:
        """Read many files with the core in a few calls, so `get` finds them ready."""
        wanted = [p for p in paths if self.handles(p) and p not in self._native]
        self._native.update(read_native(load_core(), wanted, self._style))

    def has_native(self, path: str) -> bool:
        """True when the core already read this file."""
        return path in self._native

    def get(self, path: str) -> FileFacts | None:
        """The facts of a file, or None when it is not Python or cannot be read."""
        cached = self._cache.get(path)
        if cached is not None:
            return cached
        if not self.handles(path):
            return None
        if path not in self._native:
            self.prefetch([path])
        native = self._native.get(path)
        if native is None or (native.has_error and not _readable(path)):
            return None
        facts = _facts(path, native)
        self._cache[path] = facts
        return facts


def _readable(path: str) -> bool:
    """True when the file can be opened (the core flags an unreadable file like a broken one)."""
    try:
        with open(path, "rb"):
            return True
    except OSError:
        return False


def _facts(path: str, native: NativeFacts) -> FileFacts:
    """The contract's `FileFacts` for what the core read."""
    return FileFacts(
        path=path,
        language="python",
        has_error=native.has_error,
        loc=native.loc,
        generated=native.generated,
        estimated_complexity=native.estimated_complexity,
        imports=native.imports,
        entry_reasons=native.entry_reasons,
        signals=native.signals,
        routes=native.routes,
        symbols=native.symbols,
        measures=native.measures,
        style=native.style,
    )
