"""The facts store: reads and parses each file once per scan, and hands the same facts to every consumer.

The scanner owns one store and puts it on the `ScanResult`, so the adapters, the route
finder, the call graph and the caution scorer all share it.
"""

from __future__ import annotations

from pathlib import Path
from collections.abc import Sequence

from gnost.facts.models import FileFacts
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

    def handles(self, path: str) -> bool:
        """True for files with an extractor (today, `.py`)."""
        return Path(path).suffix in self._by_extension

    def get(self, path: str, content: str | None = None) -> FileFacts | None:
        """The facts of a file, or None when there is no extractor or it cannot be read."""
        extractor = self._by_extension.get(Path(path).suffix)
        if extractor is None:
            return None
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
        facts = extractor.extract(path, content)
        self._cache[path] = (key, facts)
        return facts


def _read(path: str) -> str | None:
    """The file's text, or None when it cannot be opened."""
    try:
        return Path(path).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
