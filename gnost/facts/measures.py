"""Measures of one parsed Python file: its highest function complexity and silent `except` blocks.

Used by the caution scorer. Complexity comes from radon on the tree already parsed, so
the file is not parsed a second time; the result equals `radon.complexity.cc_visit(source)`.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from typing import Optional

try:  # radon is a dependency, but never let a parsing hiccup stop an onboarding run
    from radon.complexity import cc_visit_ast
except Exception:  # pragma: no cover
    cc_visit_ast = None

_LOG_NAMES = {
    "debug",
    "info",
    "warning",
    "warn",
    "error",
    "exception",
    "critical",
    "log",
}


@dataclass(frozen=True)
class PythonMeasures:
    """Highest cyclomatic complexity of a function (None if radon failed) and silent handlers."""

    complexity: Optional[float]
    silent_handlers: int


def handler_reports(handler: ast.ExceptHandler) -> bool:
    """True when an except block logs, prints or re-raises."""
    for node in ast.walk(handler):
        if isinstance(node, ast.Raise):
            return True
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Attribute) and func.attr in _LOG_NAMES:
                return True
            if isinstance(func, ast.Name) and func.id in {"print", "warn"}:
                return True
    return False


def read_measures(tree: ast.AST) -> PythonMeasures:
    """The complexity and the silent except blocks of a parsed file."""
    complexity: Optional[float] = None
    if cc_visit_ast is not None:
        try:
            blocks = cc_visit_ast(tree)
            complexity = float(max((b.complexity for b in blocks), default=1))
        except Exception:
            complexity = None
    silent = sum(
        1
        for node in ast.walk(tree)
        if isinstance(node, ast.ExceptHandler) and not handler_reports(node)
    )
    return PythonMeasures(complexity, silent)
