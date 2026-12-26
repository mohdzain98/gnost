"""The facts store: reads and parses each file once per scan, and hands the same facts to every consumer.

The scanner owns one store and puts it on the `ScanResult`, so the adapters, the route
finder, the call graph and the caution scorer all share it.
"""

from __future__ import annotations

import os
from typing import Dict, Optional, Sequence, Tuple

from gnost.facts.models import FileFacts
from gnost.facts.python import PythonFactsExtractor


class FactsStore:
    """Caches `FileFacts` by path.

    `get(path)` reads the file (UTF-8, undecodable bytes ignored, like every consumer did);
    `get(path, content)` uses the text it is given. Facts are re-extracted only when the
    text for that path differs from what was cached.
    """

    def __init__(
        self, extractors: Optional[Sequence[PythonFactsExtractor]] = None
    ) -> None:
        self._by_extension: Dict[str, PythonFactsExtractor] = {}
        for extractor in extractors or [PythonFactsExtractor()]:
            for extension in extractor.extensions:
                self._by_extension[extension] = extractor
        self._cache: Dict[str, Tuple[Tuple[int, int], FileFacts]] = {}

    def handles(self, path: str) -> bool:
        """True for files with an extractor (today, `.py`)."""
        return os.path.splitext(path)[1] in self._by_extension

    def get(self, path: str, content: Optional[str] = None) -> Optional[FileFacts]:
        """The facts of a file, or None when there is no extractor or it cannot be read."""
        extractor = self._by_extension.get(os.path.splitext(path)[1])
        if extractor is None:
            return None
        if content is None:
            cached = self._cache.get(path)
            if cached:
                return cached[1]
            content = self._read(path)
            if content is None:
                return None
        key = (len(content), hash(content))
        cached = self._cache.get(path)
        if cached and cached[0] == key:
            return cached[1]
        facts = extractor.extract(path, content)
        self._cache[path] = (key, facts)
        return facts

    @staticmethod
    def _read(path: str) -> Optional[str]:
        """The file's text, or None when it cannot be opened."""
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as handle:
                return handle.read()
        except OSError:
            return None
