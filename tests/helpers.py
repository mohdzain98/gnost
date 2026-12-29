"""Shared test helpers: reading a source text the way the Rust core does, from a file on disk."""

from __future__ import annotations

import tempfile
from pathlib import Path

from gnost.facts import FactsStore, FileFacts
from gnost.languages.base import ImportEdge, LanguageAdapter


def imports_of(adapter: LanguageAdapter, name: str, source: str) -> list[ImportEdge]:
    """The imports an adapter finds in `source`, which is first written to a file called `name`."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / name
        path.write_bytes(source.encode("utf-8", "surrogateescape"))
        return adapter.detect_imports(str(path), source)


def facts_of_source(source: str, style: bool = False, name: str = "a.py") -> FileFacts:
    """The facts the Rust core reads from `source`, which is first written to a file called `name`."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / name
        path.write_bytes(source.encode("utf-8", "surrogateescape"))
        facts = FactsStore(style=style).get(str(path))
    assert facts is not None
    return facts
