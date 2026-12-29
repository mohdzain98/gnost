"""Measures of one Python file: its highest function complexity and silent `except` blocks.

Read by the Rust core and used by the caution scorer.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PythonMeasures:
    """Highest cyclomatic complexity of a function (None if it could not be found) and silent handlers."""

    complexity: float | None
    silent_handlers: int
