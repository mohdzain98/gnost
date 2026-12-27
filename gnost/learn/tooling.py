"""Tooling settings a repository declares: formatter and line length, mypy strictness.

Read from `pyproject.toml` and `ruff.toml` only, so they are facts of the repository's
config, not guesses from its code.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore[no-redef]


def read_tooling(root: Path) -> dict[str, str]:
    """`line_length`, `formatter` and `mypy_strict` when the repository's config says so."""
    found: dict[str, str] = {}
    pyproject = _load(root / "pyproject.toml")
    ruff = {**pyproject.get("tool", {}).get("ruff", {}), **_load(root / "ruff.toml")}
    black = pyproject.get("tool", {}).get("black", {})
    if "line-length" in ruff:
        found.update(line_length=str(ruff["line-length"]), formatter="ruff")
    elif "line-length" in black:
        found.update(line_length=str(black["line-length"]), formatter="black")
    if pyproject.get("tool", {}).get("mypy", {}).get("strict") is True:
        found["mypy_strict"] = "true"
    return found


def _load(path: Path) -> dict[str, Any]:
    """A TOML file as a dict; empty when it is missing or broken."""
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
