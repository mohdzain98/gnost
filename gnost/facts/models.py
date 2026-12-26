"""The facts contract: everything GNOST learns about one file, read once.

`FileFacts` is what a language extractor returns and what the scanner, the route finder, the
call graph and the caution scorer read. Nothing in it is a syntax tree, so another
implementation (the Rust core planned for 0.10.0) can fill the same fields.
"""

from __future__ import annotations

from dataclasses import dataclass

from gnost.facts.imports import FrameworkSignals
from gnost.facts.measures import PythonMeasures
from gnost.facts.routes import RouteFacts
from gnost.facts.style import StyleCounts
from gnost.facts.symbols import FileSymbols
from gnost.languages.base import ImportEdge


@dataclass(frozen=True)
class FileFacts:
    """The facts of one file.

    `has_error` means it did not parse: imports and entry reasons come from text patterns,
    and the tree-based fields (`signals`, `routes`, `symbols`, `measures`) are None.
    """

    path: str
    language: str
    has_error: bool
    loc: int
    generated: bool
    estimated_complexity: float
    imports: tuple[ImportEdge, ...]
    entry_reasons: tuple[str, ...]
    signals: FrameworkSignals | None = None
    routes: RouteFacts | None = None
    symbols: FileSymbols | None = None
    measures: PythonMeasures | None = None
    style: StyleCounts | None = None  # only when the extractor was asked for it
