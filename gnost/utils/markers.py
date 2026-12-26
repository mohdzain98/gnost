"""Marker blocks: text GNOST owns inside a file it shares with the user (README.md, AGENTS.md).

A block sits between a start and an end marker comment, so a re-run replaces it instead of
adding a copy.
"""

from __future__ import annotations

import re


def replace_block(content: str, start: str, end: str, block: str) -> str | None:
    """`content` with the marked block replaced, or None when it has no such block."""
    if start not in content or end not in content:
        return None
    return re.sub(
        rf"{re.escape(start)}.*?{re.escape(end)}\n?",
        lambda _match: block,
        content,
        flags=re.DOTALL,
    )
