"""The bridge to the Rust core (`gnost_core`): many files read at once, as plain facts.

The core is used when it imports and `GNOST_CORE` is not `python`; otherwise the Python
readers do the work. A file the core could not parse is flagged and read by Python.
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from gnost.facts.style import StyleCounts


@dataclass(frozen=True)
class NativeFacts:
    """What the core read from one file; `has_error` means Python must read it."""

    has_error: bool
    loc: int
    style: StyleCounts | None = None


def load_core() -> Any | None:
    """The `gnost_core` module, or None when it is missing or switched off."""
    if os.environ.get("GNOST_CORE", "").lower() == "python":
        return None
    try:
        import gnost_core
    except ImportError:
        return None
    return gnost_core


def read_native(
    core: Any, paths: Sequence[str], want_style: bool
) -> dict[str, NativeFacts]:
    """The core's facts for each path, by path."""
    rows = core.extract(list(paths), want_style)
    return {
        path: NativeFacts(
            has_error, loc, StyleCounts(groups) if groups is not None else None
        )
        for path, has_error, loc, groups in rows
    }
