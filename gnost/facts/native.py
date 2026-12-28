"""The bridge to the Rust core (`gnost._core`): many files read at once, as plain facts.

The core is used when it imports and `GNOST_CORE` is not `python`; otherwise the Python
readers do the work. A file the core could not parse is flagged and read by Python.
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from gnost.facts.imports import FrameworkSignals
from gnost.facts.style import StyleCounts
from gnost.languages.base import ImportEdge

CONTRACT = 2  # must equal CONTRACT in rust/src/lib.rs


@dataclass(frozen=True)
class NativeFacts:
    """What the core read from one file; `has_error` means Python must read it."""

    has_error: bool
    loc: int
    generated: bool
    estimated_complexity: float
    imports: tuple[ImportEdge, ...]
    entry_reasons: tuple[str, ...]
    signals: FrameworkSignals | None = None
    style: StyleCounts | None = None


def load_core() -> Any | None:
    """The `gnost._core` module, or None when it is missing, off or of another contract."""
    if os.environ.get("GNOST_CORE", "").lower() == "python":
        return None
    try:
        from gnost import _core
    except ImportError:
        return None
    return _core if getattr(_core, "CONTRACT", None) == CONTRACT else None


def _native(raw: Any) -> NativeFacts:
    """The facts of one file from the core's plain values."""
    signals = None
    if raw.imported is not None:
        signals = FrameworkSignals(frozenset(raw.imported), frozenset(raw.called))
    return NativeFacts(
        has_error=raw.has_error,
        loc=raw.loc,
        generated=raw.generated,
        estimated_complexity=raw.complexity,
        imports=tuple(
            ImportEdge(raw.path, target, list(names), level, deferred)
            for target, names, level, deferred in raw.imports
        ),
        entry_reasons=tuple(raw.entry_reasons),
        signals=signals,
        style=StyleCounts(raw.style) if raw.style is not None else None,
    )


def read_native(
    core: Any, paths: Sequence[str], want_style: bool
) -> dict[str, NativeFacts]:
    """The core's facts for each path, by path."""
    return {raw.path: _native(raw) for raw in core.extract(list(paths), want_style)}
