"""`gnost skill`: write the skills that tell coding agents how to work in this project.

Builds the chosen skills for the languages the project uses and puts them where each
agent reads them (`gnost.skills` writers). Existing files are rewritten only when they change.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path

from gnost.agents import AgentAdapter, AgentError, AgentRunner, AgentSettings
from gnost.analysis.languages import AnalysisLanguages
from gnost.ci.exit_codes import ExitCode
from gnost.cli.commands.analysis import Analysis
from gnost.config.settings import ConfigError, GnostConfig, load_config
from gnost.learn import StyleRules, learned_rules, project_id, read_tooling
from gnost.skills import (
    ALL,
    KINDS,
    WRITERS,
    SkillContext,
    SkillDocument,
    SkillError,
    SkillRewriter,
    build_skills,
    canonical_writer,
    find_own_rules,
    hints,
    publish,
    read_findings,
    read_insights,
)

DEFAULT_WRITERS = (
    "claude-skills",
    "agents-skills",
)  # Claude Code; Codex and Gemini CLI
USER_WRITERS = (
    "claude-skills",
    "agents-skills",
    "claude-rules",
)  # the targets that have a user-level place
MCP_HINT = "Let the agent call GNOST: claude mcp add gnost -- gnost mcp .  (see gnost.readthedocs.io/en/latest/agents.html)"
__all__ = ["KINDS", "WRITERS", "canonical_writer", "run"]


def run(
    path: str,
    kind: str = ALL,
    writers: Sequence[str] = (),
    languages: Sequence[str] = (),
    dry_run: bool = False,
    user: bool = False,
    agent: str | None = None,
) -> int:
    """Write the skills; returns an exit code. `user` writes the style skill to your home.

    `agent` rewords the skills with your agent ("" is the saved choice); None leaves them as generated.
    """
    writers = [canonical_writer(name) for name in writers]
    adapter = None
    if agent is not None:
        try:
            adapter = AgentSettings().resolve(agent)
        except AgentError as exc:
            print(f"gnost: {exc}", file=sys.stderr)
            return int(ExitCode.USAGE)
    if user:
        return _write_user_style(kind, writers, dry_run, adapter)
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
    if not used and kind in (ALL, "quality"):
        print("gnost: no supported source files found", file=sys.stderr)
        return int(ExitCode.USAGE)
    try:
        skills, skipped = build_skills(kind, _context(root, config, used, kind))
    except SkillError as exc:
        print(f"gnost: {exc}", file=sys.stderr)
        return int(ExitCode.USAGE)
    skills, refused = _reword(skills, adapter)
    names = _writer_names(writers)
    for result in publish(skills, names, root, dry_run):
        print(f"{result.status:13} {_shown(result.path, root)}")
    for note in [*skipped, *refused, *hints(names)]:
        print(f"note: {note}")
    print(MCP_HINT)
    return int(ExitCode.OK)


def _context(
    root: Path, config: GnostConfig, languages: tuple[str, ...], kind: str
) -> SkillContext:
    """The facts the generators read; what was learned is read only for the style skill."""
    return SkillContext(
        languages,
        read_insights(root, config.output_dir),
        config.architecture_settings(),
        read_findings(root, config.output_dir),
        _style(root) if kind == "style" else None,
        find_own_rules(root),
    )


def _style(root: Path) -> StyleRules | None:
    """The learned style for this project, with the tooling its own config declares."""
    return learned_rules(project=project_id(root), tooling=read_tooling(root))


def _reword(
    skills: list[SkillDocument], adapter: AgentAdapter | None
) -> tuple[list[SkillDocument], list[str]]:
    """The skills with the agent's wording where it passed the checks, and a note for each that did not."""
    if adapter is None:
        return skills, []
    print(
        f"Asking {adapter.name} to reword {len(skills)} skill(s); it sees only their text..."
    )
    rewriter = SkillRewriter(AgentRunner(adapter))
    out: list[SkillDocument] = []
    notes: list[str] = []
    for skill in skills:
        try:
            out.append(rewriter.reword(skill))
        except AgentError as exc:
            out.append(skill)
            notes.append(
                f"{skill.name}: the agent's wording was refused ({exc}); kept the generated one"
            )
    return out, notes


def _write_user_style(
    kind: str, writers: Sequence[str], dry_run: bool, adapter: AgentAdapter | None
) -> int:
    """Put the style skill in your home folder, where every project's agent reads it."""
    chosen = list(writers) or list(DEFAULT_WRITERS)
    if kind != "style" or not set(chosen) <= set(USER_WRITERS):
        print(
            f"gnost: --user is for --kind style, with --writer {' or '.join(USER_WRITERS)}",
            file=sys.stderr,
        )
        return int(ExitCode.USAGE)
    try:
        skills, _ = build_skills(kind, SkillContext((), style=learned_rules()))
    except SkillError as exc:
        print(f"gnost: {exc}", file=sys.stderr)
        return int(ExitCode.USAGE)
    skills, refused = _reword(skills, adapter)
    home = Path.home()
    for result in publish(skills, chosen, home, dry_run):
        print(f"{result.status:13} {_shown(result.path, home)} (in your home folder)")
    for note in refused:
        print(f"note: {note}")
    return int(ExitCode.OK)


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
