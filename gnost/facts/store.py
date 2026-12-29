"""The facts store: reads and parses each file once per scan, and hands the same facts to every consumer.

The scanner owns one store and puts it on the `ScanResult`, so the adapters, the route
finder, the call graph and the caution scorer all share it.
"""

from __future__ import annotations

from pathlib import Path
from collections.abc import Sequence

from gnost.facts.models import FileFacts
from gnost.facts.native import NativeFacts, load_core, read_native
from gnost.facts.python import PythonFactsExtractor


class FactsStore:
    """Caches `FileFacts` by path.

    `get(path)` reads the file (UTF-8, undecodable bytes ignored); `get(path, content)` uses
    the text given. Facts are re-extracted only when the text for a path changes.
    """

    def __init__(
        self, extractors: Sequence[PythonFactsExtractor] | None = None
    ) -> None:
        self._by_extension: dict[str, PythonFactsExtractor] = {}
        for extractor in extractors or [PythonFactsExtractor()]:
            for extension in extractor.extensions:
                self._by_extension[extension] = extractor
        self._cache: dict[str, tuple[tuple[int, int], FileFacts]] = {}
        self._native: dict[str, NativeFacts] = {}

    def handles(self, path: str) -> bool:
        """True for files with an extractor (today, `.py`)."""
        return Path(path).suffix in self._by_extension

    def prefetch(self, paths: Sequence[str], want_style: bool = False) -> bool:
        """Read many files with the Rust core in one call; False when the core is not in use.

        `get` then takes the core's numbers for those files and reads the rest with Python.
        """
        core = load_core()
        if core is None:
            return False
        wanted = [p for p in paths if self.handles(p)]
        self._native.update(read_native(core, wanted, want_style))
        return True

    def has_native(self, path: str) -> bool:
        """True when the core already read this file."""
        return path in self._native

    def get(self, path: str, content: str | None = None) -> FileFacts | None:
        """The facts of a file, or None when there is no extractor or it cannot be read."""
        extractor = self._by_extension.get(Path(path).suffix)
        if extractor is None:
            return None
        from_disk = content is None
        if content is None:
            cached = self._cache.get(path)
            if cached:
                return cached[1]
            content = _read(path)
            if content is None:
                return None
        key = (len(content), hash(content))
        cached = self._cache.get(path)
        if cached and cached[0] == key:
            return cached[1]
        native = self._native.get(path) if from_disk else None
        facts = extractor.extract(path, content, native)
        self._cache[path] = (key, facts)
        return facts


def _read(path: str) -> str | None:
    """The file's text, or None when it cannot be opened."""
    try:
        return Path(path).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
