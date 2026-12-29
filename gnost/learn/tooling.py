"""Tooling settings a repository declares: formatter and line length, mypy strictness.

Read from `pyproject.toml` and `ruff.toml` only, so they are facts of the repository's
config, not guesses from its code.
"""

from __future__ import annotations

import json
import re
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
    found.update(_read_es_tooling(root))
    return found


def _read_es_tooling(root: Path) -> dict[str, str]:
    """Prettier, TypeScript strictness and the module type of a JavaScript or TypeScript project."""
    found: dict[str, str] = {}
    package = _load_json(root / "package.json")
    prettier = (
        package.get("prettier") if isinstance(package.get("prettier"), dict) else {}
    )
    for name in (".prettierrc", ".prettierrc.json"):
        prettier = prettier or _load_json(root / name)
    if "printWidth" in prettier:
        found["prettier_width"] = str(prettier["printWidth"])
    if "semi" in prettier:
        found["prettier_semi"] = str(bool(prettier["semi"])).lower()
    if "singleQuote" in prettier:
        found["prettier_quote"] = "single" if prettier["singleQuote"] else "double"
    options = _load_json(root / "tsconfig.json").get("compilerOptions")
    if isinstance(options, dict) and options.get("strict") is True:
        found["ts_strict"] = "true"
    if package.get("type") == "module":
        found["es_module"] = "module"
    return found


def _load_json(path: Path) -> dict[str, Any]:
    """A JSON file (comments and trailing commas allowed, as tsconfig has them) as a dict."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return {}
    for candidate in (text, _without_comments(text)):
        try:
            value = json.loads(candidate)
        except ValueError:
            continue
        return value if isinstance(value, dict) else {}
    return {}


def _without_comments(text: str) -> str:
    """The text without `//` and `/* */` comments outside strings, and without trailing commas."""
    text = re.sub(
        r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/',
        lambda m: m.group(1) or "",
        text,
        flags=re.S,
    )
    return re.sub(r",(\s*[}\]])", r"\1", text)


def _load(path: Path) -> dict[str, Any]:
    """A TOML file as a dict; empty when it is missing or broken."""
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
