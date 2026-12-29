"""Reading a project's UI: the core's counts per file, and the stack its own config declares.

The counts (`ui.family`, `ui.spacing.kind`, ...) are summed over the project's files; the stack comes
from `package.json`, `tailwind.config.*` and `components.json`. Files are only read, never run.
"""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gnost.facts import StyleCounts, merge_counts
from gnost.facts.native import load_core
from gnost.scanner.filters import is_gitignored, load_gitignore

UI_SUFFIXES = frozenset(
    {".css", ".scss", ".sass", ".pcss", ".html", ".htm", ".vue", ".svelte", ".astro"}
    | {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts"}
)
CONFIG_NAMES = (
    "tailwind.config.ts",
    "tailwind.config.js",
    "tailwind.config.mjs",
    "tailwind.config.cjs",
)
V4_PACKAGES = ("@tailwindcss/vite", "@tailwindcss/postcss", "@tailwindcss/cli")
PLUGINS = (
    "@tailwindcss/typography",
    "@tailwindcss/forms",
    "@tailwindcss/aspect-ratio",
    "@tailwindcss/container-queries",
    "daisyui",
    "tailwindcss-animate",
    "tw-animate-css",
)
HELPER_PACKAGES = (
    "class-variance-authority",
    "clsx",
    "classnames",
    "tailwind-merge",
    "tailwind-variants",
)
SORT_PLUGIN = "prettier-plugin-tailwindcss"
DARK_MODE = re.compile(r"""darkMode\s*:\s*(?:\[\s*)?["'](\w+)["']""")


@dataclass(frozen=True)
class UiStack:
    """What the project's own config says it builds its UI with."""

    tailwind: str = ""  # major version, "" when the config does not say
    config: str = ""  # the tailwind.config file, "" when there is none
    dark_mode: str = ""
    sorted_classes: bool = False  # prettier-plugin-tailwindcss is installed
    plugins: tuple[str, ...] = ()
    helpers: tuple[str, ...] = ()
    shadcn: str = ""  # the style in components.json ("default" when it names none)

    @property
    def uses_tailwind(self) -> bool:
        """True when the config or the dependencies name Tailwind."""
        return bool(self.tailwind or self.config)


@dataclass(frozen=True)
class UiFacts:
    """The summed UI counts of a project, the number of files they come from, and its stack."""

    counts: StyleCounts
    files: int
    stack: UiStack

    @property
    def empty(self) -> bool:
        """True when nothing about classes or CSS was found."""
        return not self.counts.groups and not self.stack.uses_tailwind


class UiReader:
    """Reads the UI counts of a project's files with the Rust core."""

    def read(self, root: Path, files: Sequence[str]) -> UiFacts:
        """The facts of the UI files among `files` (those the .gitignore covers are left out)."""
        ignored = load_gitignore(str(root))
        paths = [
            p
            for p in files
            if Path(p).suffix.lower() in UI_SUFFIXES
            and not is_gitignored(p, str(root), ignored)
        ]
        found = [
            StyleCounts({g: dict(o) for g, o in raw.counts.items()})
            for raw in load_core().extract_ui(paths)
            if not raw.has_error and not raw.generated
        ]
        return UiFacts(merge_counts(found), len(found), read_stack(root))


def read_stack(root: Path) -> UiStack:
    """The stack from `package.json`, `tailwind.config.*` and `components.json`."""
    package = _json(root / "package.json")
    names = {
        **_section(package, "dependencies"),
        **_section(package, "devDependencies"),
    }
    config = next((n for n in CONFIG_NAMES if (root / n).is_file()), "")
    shadcn = _json(root / "components.json")
    return UiStack(
        tailwind=_major(names),
        config=config,
        dark_mode=_dark_mode(root / config) if config else "",
        sorted_classes=SORT_PLUGIN in names,
        plugins=tuple(p for p in PLUGINS if p in names),
        helpers=tuple(p for p in HELPER_PACKAGES if p in names),
        shadcn=str(shadcn.get("style") or "default") if shadcn else "",
    )


def _major(names: dict[str, Any]) -> str:
    """The major Tailwind version: from its dependency, else from the v4 plugins."""
    found = re.search(r"\d+", str(names.get("tailwindcss", "")))
    if found:
        return found.group()
    return "4" if any(p in names for p in V4_PACKAGES) else ""


def _dark_mode(path: Path) -> str:
    """The `darkMode` strategy a config names (`class`, `media`, `selector`), or ''."""
    try:
        found = DARK_MODE.search(path.read_text(encoding="utf-8"))
    except OSError:
        return ""
    return found.group(1) if found else ""


def _section(package: dict[str, Any], key: str) -> dict[str, Any]:
    value = package.get(key)
    return value if isinstance(value, dict) else {}


def _json(path: Path) -> dict[str, Any]:
    """A JSON file as a dict; empty when it is missing, broken or not an object."""
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}
