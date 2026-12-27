"""The project's own instructions for coding agents: CLAUDE.md, rules and skills it already has.

Only names are listed, never contents (a cloned repository's text is not ours to pass on).
GNOST's own generated files (`gnost-*`) are left out. Used by the project skill.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

INSTRUCTION_FILES = ("CLAUDE.md", "AGENTS.md", "GEMINI.md", ".cursorrules")
RULE_FOLDERS = (".claude/rules", ".cursor/rules")
SKILL_FOLDERS = (".claude/skills", ".agents/skills")
GENERATED_PREFIX = "gnost-"
MAX_RULES = 8


@dataclass(frozen=True)
class OwnRule:
    """One instruction file or skill of the project; `path` is relative to the project root."""

    path: str
    kind: str  # "instructions", "rule" or "skill"

    @property
    def line(self) -> str:
        """The bullet that names it."""
        return f"- {self.path}" + (
            "" if self.kind == "instructions" else f" ({self.kind})"
        )


def find_own_rules(root: Path) -> tuple[OwnRule, ...]:
    """The project's own instruction files, rules and skills, in a fixed order."""
    found = [
        OwnRule(name, "instructions")
        for name in INSTRUCTION_FILES
        if (root / name).is_file()
    ]
    for folder in RULE_FOLDERS:
        found += [OwnRule(_rel(p, root), "rule") for p in _files(root / folder)]
    for folder in SKILL_FOLDERS:
        found += [
            OwnRule(_rel(p.parent, root), "skill")
            for p in sorted((root / folder).glob("*/SKILL.md"))
            if not p.parent.name.startswith(GENERATED_PREFIX)
        ]
    return tuple(found)


def _files(folder: Path) -> list[Path]:
    """The rule files in a folder, without GNOST's own."""
    if not folder.is_dir():
        return []
    return [
        p
        for p in sorted(folder.iterdir())
        if p.is_file() and not p.name.startswith(GENERATED_PREFIX)
    ]


def _rel(path: Path, root: Path) -> str:
    """The path below the project root, with forward slashes."""
    return path.relative_to(root).as_posix()
