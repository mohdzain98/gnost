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
from gnost.facts.style import read_style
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
        """The facts of one file; `native` is what the Rust core read of it, if it did."""
        if native is not None and self._complete(native):
            return self._with_native(native, path)  # no parse in Python
        tree = _parse(content)
        if tree is None:
            return self._unparsed(path, content)
        return self._with_tree(path, content, tree)

    def _complete(self, native: NativeFacts) -> bool:
        """Whether the core read every fact this extractor needs."""
        return not native.has_error and (not self.style or native.style is not None)

    def _unparsed(self, path: str, content: str) -> FileFacts:
        """Facts of a file that does not parse, from text patterns."""
        return FileFacts(
            path=path,
            language=self.language,
            has_error=True,
            loc=count_lines(content),
            generated=is_generated(path, content),
            estimated_complexity=estimated_complexity(content),
            imports=tuple(imports_regex(path, content)),
            entry_reasons=entry_reasons_regex(content),
        )

    def _with_tree(self, path: str, content: str, tree: ast.AST) -> FileFacts:
        """Every fact from the one tree."""
        loc = count_lines(content)
        guard, signals = read_signals(tree)
        return FileFacts(
            path=path,
            language=self.language,
            has_error=False,
            loc=loc,
            generated=is_generated(path, content),
            estimated_complexity=estimated_complexity(content),
            imports=tuple(read_imports(path, tree)),
            entry_reasons=entry_reasons(guard, signals),
            signals=signals,
            routes=read_routes(path, tree),
            symbols=read_symbols(path, tree),
            measures=read_measures(tree),
            style=read_style(tree, loc) if self.style else None,
        )

    def _with_native(self, native: NativeFacts, path: str) -> FileFacts:
        """The facts the core read."""
        return FileFacts(
            path=path,
            language=self.language,
            has_error=False,
            loc=native.loc,
            generated=native.generated,
            estimated_complexity=native.estimated_complexity,
            imports=native.imports,
            entry_reasons=native.entry_reasons,
            signals=native.signals,
            routes=native.routes,
            symbols=native.symbols,
            measures=native.measures,
            style=native.style if self.style else None,
        )


def _parse(content: str) -> ast.AST | None:
    """The syntax tree of the text, or None when it is not valid Python."""
    try:
        return ast.parse(content)
    except (SyntaxError, ValueError):
        return None
