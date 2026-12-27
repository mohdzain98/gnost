"""Line counts for the files GNOST counts but does not read: notebooks, HTML and CSS.

They reach `stats` and `summary` only; no graph, flow or `analyze` rule sees them. A notebook is
counted by cell, and minified or GNOST-written files are left out.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

MINIFIED_LINE = 300  # average characters per line above which a file is a bundle
MINIFIED_MIN_SIZE = 2000  # a short file with long lines is still hand-written
GNOST_PAGE_MARKER = "gnost:pages"  # written by `gnost onboard --pages`
MARKER_WINDOW = 4096


@dataclass(frozen=True)
class NotebookCounts:
    """Lines of a notebook: code cells as code, markdown cells as comments, blank lines apart."""

    code: int
    comments: int
    blanks: int
    code_cells: int
    markdown_cells: int
    kernel: str


def read_notebook(text: str) -> NotebookCounts | None:
    """Count a notebook's cells; None when the text is not a notebook (outputs are ignored)."""
    try:
        data = json.loads(text)
        cells = data["cells"]
        kernel = str(
            (data.get("metadata") or {}).get("language_info", {}).get("name")
            or (data.get("metadata") or {}).get("kernelspec", {}).get("language")
            or ""
        )
        code = comments = blanks = code_cells = markdown_cells = 0
        for cell in cells:
            source = cell.get("source", "")
            lines = source.splitlines() if isinstance(source, str) else _lines(source)
            kind = cell.get("cell_type")
            if kind == "code":
                code_cells += 1
            elif kind == "markdown":
                markdown_cells += 1
            else:
                continue  # raw cells hold neither code nor prose
            filled = sum(1 for line in lines if line.strip())
            blanks += len(lines) - filled
            if kind == "code":
                code += filled
            else:
                comments += filled
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
    return NotebookCounts(code, comments, blanks, code_cells, markdown_cells, kernel)


def _lines(source: list[object]) -> list[str]:
    """A notebook stores source as a list of lines that keep their newline."""
    return [str(part).rstrip("\r\n") for part in source]


def is_minified(text: str) -> bool:
    """True for a file whose lines are far longer than anyone writes by hand."""
    lines = [line for line in text.splitlines() if line.strip()]
    if len(text) < MINIFIED_MIN_SIZE or not lines:
        return False
    return len(text) / len(lines) > MINIFIED_LINE


def is_gnost_page(text: str) -> bool:
    """True for an HTML page GNOST wrote itself (the Pages explorer)."""
    return GNOST_PAGE_MARKER in text[:MARKER_WINDOW]
