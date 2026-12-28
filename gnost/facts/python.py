"""The Python facts extractor: parse a file once and read every fact from that one tree."""

from __future__ import annotations

import ast

from gnost.facts.imports import (
    entry_reasons,
    entry_reasons_regex,
    imports_regex,
    read_imports,
    read_signals,
)
from gnost.facts.measures import read_measures
from gnost.facts.models import FileFacts
from gnost.facts.native import NativeFacts
from gnost.facts.routes import read_routes
from gnost.facts.style import StyleCounts, read_style
from gnost.facts.symbols import read_symbols
from gnost.facts.text import count_lines, estimated_complexity, is_generated


class PythonFactsExtractor:
    """Turns the text of a `.py` file into `FileFacts` with a single `ast.parse`.

    A file that does not parse still yields facts (`has_error`), built from text patterns.
    """

    language = "python"
    extensions = (".py",)

    def __init__(self, style: bool = False) -> None:
        self.style = style  # also count the style choices (`gnost learn`)

    def extract(
        self, path: str, content: str, native: NativeFacts | None = None
    ) -> FileFacts:
        """The facts of one file; `native` carries the Rust core's style counts when it read it."""
        common = {
            "path": path,
            "language": self.language,
            "loc": count_lines(content),
            "generated": is_generated(path, content),
            "estimated_complexity": estimated_complexity(content),
        }
        tree = _parse(content)
        if tree is None:
            return FileFacts(
                has_error=True,
                imports=tuple(imports_regex(path, content)),
                entry_reasons=entry_reasons_regex(content),
                **common,  # type: ignore[arg-type]
            )
        guard, signals = read_signals(tree)
        return FileFacts(
            has_error=False,
            imports=tuple(read_imports(path, tree)),
            entry_reasons=entry_reasons(guard, signals),
            signals=signals,
            routes=read_routes(path, tree),
            symbols=read_symbols(path, tree),
            measures=read_measures(tree),
            style=self._style(tree, common["loc"], native),  # type: ignore[arg-type]
            **common,  # type: ignore[arg-type]
        )

    def _style(
        self, tree: ast.AST, loc: int, native: NativeFacts | None
    ) -> StyleCounts | None:
        """The style counts, from the core when it read them, else from the tree."""
        if not self.style:
            return None
        if native is not None and native.style is not None:
            return native.style
        return read_style(tree, loc)


def _parse(content: str) -> ast.AST | None:
    """The syntax tree of the text, or None when it is not valid Python."""
    try:
        return ast.parse(content)
    except (SyntaxError, ValueError):
        return None
