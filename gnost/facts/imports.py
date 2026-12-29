"""Framework signals of one Python file: what it imports and which calls it makes.

Read by the Rust core; `entry_reasons` of the facts are derived from them.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FrameworkSignals:
    """What a file imports (top-level module names) and which calls it makes, for a framework guess."""

    imported: frozenset[str]
    called: frozenset[str]
