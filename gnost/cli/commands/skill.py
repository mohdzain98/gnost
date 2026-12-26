"""`gnost skill`: write the skills that tell coding agents how to work in this project.

Builds the chosen skills for the languages the project uses and puts them where each
agent reads them (`gnost.skills` writers). Existing files are rewritten only when they change.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path

from gnost.analysis.languages import AnalysisLanguages
from gnost.ci.exit_codes import ExitCode
from gnost.cli.commands.analysis import Analysis
from gnost.config.settings import ConfigError, GnostConfig, load_config
from gnost.skills import (
    ALL,
    KINDS,
    WRITERS,
    SkillContext,
    SkillError,
    build_skills,
    publish,
    read_findings,
    read_insights,
)

DEFAULT_WRITERS = ("agent-skills",)
MCP_HINT = "Let the agent call GNOST: claude mcp add gnost -- gnost mcp .  (see gnost.readthedocs.io/en/latest/agents.html)"
__all__ = ["KINDS", "WRITERS", "run"]


def run(
    path: str,
    kind: str = ALL,
    writers: Sequence[str] = (),
    languages: Sequence[str] = (),
    dry_run: bool = False,
) -> int:
    """Write the skills; returns an exit code."""
    root = Path(path).resolve()
    if not root.is_dir():
        print(f"gnost: not a folder: {root}", file=sys.stderr)
        return int(ExitCode.USAGE)
    try:
        config = load_config(str(root))
    except ConfigError as exc:
        print(f"gnost: {exc}", file=sys.stderr)
        return int(ExitCode.USAGE)
    used = tuple(languages) or _languages_in(root, config.exclude)
    if not used:
        print("gnost: no supported source files found", file=sys.stderr)
        return int(ExitCode.USAGE)
    try:
        skills, skipped = build_skills(kind, _context(root, config, used))
    except SkillError as exc:
        print(f"gnost: {exc}", file=sys.stderr)
        return int(ExitCode.USAGE)
    for result in publish(skills, _writer_names(writers), root, dry_run):
        print(f"{result.status:13} {_shown(result.path, root)}")
    for note in skipped:
        print(f"note: {note}")
    print(MCP_HINT)
    return int(ExitCode.OK)


def _context(
    root: Path, config: GnostConfig, languages: tuple[str, ...]
) -> SkillContext:
    """The facts the generators read: insights, architecture rules and the last findings."""
    return SkillContext(
        languages,
        read_insights(root, config.output_dir),
        config.architecture_settings(),
        read_findings(root, config.output_dir),
    )


def _writer_names(requested: Sequence[str]) -> list[str]:
    """The writers to run: the default, or the ones named (`all` means every one)."""
    if not requested:
        return list(DEFAULT_WRITERS)
    if "all" in requested:
        return list(WRITERS)
    return list(dict.fromkeys(requested))  # in order, without repeats


def _languages_in(root: Path, exclude: list[str]) -> tuple[str, ...]:
    """The analyzable languages that have files in the project."""
    files, _ = Analysis().collect_code_files(str(root), exclude=exclude)
    names = AnalysisLanguages()
    return tuple(sorted({lang for f in files if (lang := names.language_of(f))}))


def _shown(path: Path, root: Path) -> str:
    """A path relative to the project root when it is inside it."""
    return str(path.relative_to(root)) if path.is_relative_to(root) else str(path)
