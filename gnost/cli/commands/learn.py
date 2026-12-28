"""`gnost learn`: learn the style of a repository and keep its counts in `~/.gnost/.learn/`.

`gnost learn .` adds a repository of yours, named by its folder; `gnost learn URL` learns someone
else's as a reference. Files are only parsed, never run, and only counts are kept.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from dataclasses import dataclass, replace

from rich.console import Console
from rich.markup import escape
from rich.padding import Padding

from gnost.agents import AgentAdapter, AgentError, AgentRunner, AgentSettings
from gnost.analysis.languages import AnalysisLanguages
from gnost.ci.exit_codes import ExitCode
from gnost.cli.commands.analysis import Analysis
from gnost.cli.commands.onboard import resolve_repo_root
from gnost.config.settings import ConfigError, load_config
from gnost.facts import StyleCounts, merge_counts
from gnost.learn import (
    PatternFinder,
    PatternRequest,
    PatternResult,
    ProfileStore,
    StyleProfile,
    build_request,
    closest_to_typical,
    derive_rules,
    merge_profiles,
    core_reads_es,
    es_files,
    read_parts,
    read_score,
    read_sent_file,
    read_tooling,
    repo_id,
    repository_address,
)

DEFAULT_MAX_FILES = 10  # files sent to the agent


@dataclass(frozen=True)
class LearnOptions:
    """What the command line asked for besides the folder.

    `agent` is None for no agent, "" for the saved choice, or an agent name.
    """

    name: str | None = None
    list_only: bool = False
    forget: str | None = None
    patterns: str | None = None  # a profile name: show its agent patterns
    remove: int | None = None  # with `patterns`: the number of the one to remove
    remote: bool = False
    source: str | None = None
    slug: str | None = None
    agent: str | None = None
    max_files: int = DEFAULT_MAX_FILES
    dry_run: bool = (
        False  # with an agent: show the files that would be sent, send nothing
    )
    no_agent: bool = False  # ignore `[learn] agent = true` for this run
    blend: bool = False  # keep it as a repository you follow: merged into your style


def run(path: str = ".", options: LearnOptions | None = None) -> int:
    """Learn a repository, list the profiles or forget one; returns an exit code."""
    options = options or LearnOptions()
    store = ProfileStore()
    if options.forget is not None:
        return _forget(store, options.forget)
    if options.list_only:
        return _list(store)
    if options.patterns is not None:
        return _patterns(store, options.patterns, options.remove)
    if options.agent is None and not options.no_agent and not options.remote:
        options = replace(options, agent=_configured_agent(Path(path)))
    if options.dry_run and options.agent is None:
        print("gnost: --dry-run needs --agent", file=sys.stderr)
        return int(ExitCode.USAGE)
    adapter = None
    if options.agent is not None:
        try:
            adapter = AgentSettings().resolve(options.agent, options.remote)
        except AgentError as exc:
            print(f"gnost: {exc}", file=sys.stderr)
            return int(ExitCode.USAGE)
    return _learn(store, Path(path), options, adapter)


def _configured_agent(path: Path) -> str | None:
    """ "" (the saved agent) when `[learn] agent = true` and you chose one; else None.

    The file only switches the saved choice on, it never names an agent.
    """
    if not path.is_dir():
        return None
    try:
        config = load_config(resolve_repo_root(str(path)))
    except ConfigError:
        return None  # _learn reports it
    if not config.learn_agent:
        return None
    choice = AgentSettings().load()
    if choice is None:
        print(
            "note: [learn] agent is on, but no agent is chosen: run `gnost agent use NAME`",
            file=sys.stderr,
        )
        return None
    print(f"using {choice.name} (from .gnost.toml)")
    return ""


def _learn(
    store: ProfileStore,
    path: Path,
    options: LearnOptions,
    adapter: AgentAdapter | None,
) -> int:
    if not path.is_dir():
        print(f"gnost: not a folder: {path}", file=sys.stderr)
        return int(ExitCode.USAGE)
    remote = options.remote
    root = path.resolve() if remote else Path(resolve_repo_root(str(path)))
    exclude = []
    output_dir = None
    if not remote:  # a cloned repository's own .gnost.toml is never read
        try:
            config = load_config(str(root))
        except ConfigError as exc:
            print(f"gnost: {exc}", file=sys.stderr)
            return int(ExitCode.USAGE)
        exclude, output_dir = config.exclude, config.output_dir
    files, _ = Analysis().collect_code_files(
        str(root),
        exclude=exclude,
        languages=AnalysisLanguages(["python", "javascript", "typescript"]),
    )
    if es_files(files) and not core_reads_es():
        print(
            "gnost: JavaScript and TypeScript need the Rust core, which is not in use here; "
            "learning from Python files only",
            file=sys.stderr,
        )
    parts = read_parts(files, root)
    if not parts:
        print(
            "gnost: no Python, JavaScript or TypeScript files to learn from",
            file=sys.stderr,
        )
        return int(ExitCode.USAGE)
    counts = merge_counts(part for _, part in parts)
    reference = remote or options.name is not None
    profile = StyleProfile(
        name=options.name or (options.slug if remote and options.slug else root.name),
        role="blend" if options.blend else "reference" if reference else "me",
        repo_id=repo_id(options.source or repository_address(root)),
        files=len(parts),
        score=None if remote else read_score(root, output_dir),
        counts=counts,
        tooling=read_tooling(root),
        learned=date.today().isoformat(),
    )
    problem = ""
    if adapter is not None:
        request = _request(profile, parts, root, options.max_files)
        _announce(adapter, request, options.dry_run)
        if options.dry_run:
            return int(ExitCode.OK)
        try:
            result = PatternFinder(AgentRunner(adapter)).find(request)
            profile = replace(profile, patterns=result.kept)
            _show_verdicts(result)
        except AgentError as exc:
            problem = str(exc)
    store.save(profile)
    _report(profile)
    if problem:
        print(
            f"gnost: the agent's patterns were not stored: {problem}", file=sys.stderr
        )
        return int(ExitCode.ERROR)
    return int(ExitCode.OK)


def _request(
    profile: StyleProfile,
    parts: list[tuple[str, StyleCounts]],
    root: Path,
    max_files: int,
) -> PatternRequest:
    """The prompt about the files closest to the repository's typical style."""
    measured = [r.text for r in derive_rules(merge_profiles([profile])).rules]
    sent = []
    for path in closest_to_typical(parts, profile.counts, max_files * 2):
        item = read_sent_file(path, root)
        if item is not None:
            sent.append(item)
        if len(sent) == max_files:
            break
    return build_request(measured, sent)


def _announce(adapter: AgentAdapter, request: PatternRequest, dry_run: bool) -> None:
    """Say what goes to the agent, file by file, before anything is sent."""
    count = f"{len(request.files)} files (about {request.tokens:,} tokens)"
    if dry_run:
        print(f"Would send {count} to {adapter.name}. Nothing is sent or saved:")
    else:
        print(
            f"Sending {count} to {adapter.name}, which keeps them under your own account:"
        )
    for item in request.files:
        print(f"  {item.path} ({len(item.lines)} lines)")
    if not dry_run:
        print("Waiting for its answer...")


AREA_COLORS = {
    "architecture": "cyan",
    "design": "magenta",
    "error-handling": "red",
    "testing": "yellow",
    "api": "blue",
    "domain-naming": "green",
}  # any other area is shown in white
INDENT = (0, 0, 0, 3)


def _show_verdicts(result: PatternResult) -> None:
    """Print what the agent proposed: each pattern kept, and each dropped with its reason.

    Rich drops the colours when the output is not a terminal or NO_COLOR is set.
    """
    console = Console(highlight=False)
    kept, dropped = len(result.kept), len(result.dropped)
    lost = f", [red]{dropped} dropped[/]" if dropped else ""
    console.print(
        f"[bold]The agent proposed {kept + dropped} patterns:[/] [green]{kept} kept[/]{lost}."
    )
    number = 0
    for pattern in result.kept:
        number += 1
        color = AREA_COLORS.get(pattern.area, "white")
        tag = escape(f"[{pattern.area}]")
        console.print(
            f"\n[bold]{number}.[/] [bold green]kept[/] [bold {color}]{tag}[/]"
        )
        console.print(Padding(escape(pattern.text), INDENT))
        places = ", ".join(f"{e.file}:{e.line}" for e in pattern.evidence)
        console.print(Padding(f"[dim]seen at:[/] [cyan]{escape(places)}[/]", INDENT))
    for item in result.dropped:
        number += 1
        console.print(f"\n[bold]{number}.[/] [bold red]dropped[/]")
        console.print(Padding(f"[dim]{escape(item.text or '(no text)')}[/]", INDENT))
        console.print(Padding(f"[yellow]because {escape(item.reason)}[/]", INDENT))
    console.print()


def _report(profile: StyleProfile) -> None:
    score = (
        f"GNOST score {profile.score:.1f}"
        if profile.score is not None
        else "not analyzed"
    )
    print(
        f"Learned {profile.files} files as '{profile.name}' ({profile.role}; {score})."
    )
    if profile.score is None:
        print("  Run `gnost analyze . -o` first to weight this profile by its score.")
    if profile.patterns:
        print(
            f"  {len(profile.patterns)} patterns from your agent were checked and kept."
        )
    print(
        "  Only counts and validated patterns were kept (no code). Use: gnost skill --kind style"
    )


def _list(store: ProfileStore) -> int:
    loaded = store.load()
    for profile in loaded.profiles:
        score = f"{profile.score:.1f}" if profile.score is not None else "-"
        print(
            f"{profile.name:16} {profile.role:10} {profile.files:5} files  score {score:>4}  "
            f"{profile.learned}  {profile.repo_id}"
        )
    if not loaded.profiles:
        print("Nothing learned yet. Run: gnost learn .")
    for problem in loaded.problems:
        print(f"warning: {problem}", file=sys.stderr)
    return int(ExitCode.OK)


def _patterns(store: ProfileStore, name: str, remove: int | None) -> int:
    """Show the agent patterns stored for a profile, or remove the numbered one."""
    matches = [p for p in store.load().profiles if p.name == name]
    if len(matches) != 1:
        found = "no profile" if not matches else "several profiles"
        print(f"gnost: {found} named '{name}'", file=sys.stderr)
        return int(ExitCode.USAGE)
    profile = matches[0]
    if remove is None:
        return _show_patterns(profile)
    if not 1 <= remove <= len(profile.patterns):
        print(
            f"gnost: '{name}' has {len(profile.patterns)} patterns; there is no number {remove}",
            file=sys.stderr,
        )
        return int(ExitCode.USAGE)
    kept = tuple(p for n, p in enumerate(profile.patterns, 1) if n != remove)
    store.save(replace(profile, patterns=kept))
    print(f"Removed pattern {remove}: {profile.patterns[remove - 1].text}")
    return int(ExitCode.OK)


def _show_patterns(profile: StyleProfile) -> int:
    """Print each pattern with its number, area and evidence."""
    if not profile.patterns:
        print(f"'{profile.name}' has no agent patterns. Run: gnost learn . --agent")
    for number, pattern in enumerate(profile.patterns, 1):
        print(f"{number}. [{pattern.area}] {pattern.text}")
        places = ", ".join(f"{e.file}:{e.line}" for e in pattern.evidence)
        print(f"   {places}")
    return int(ExitCode.OK)


def _forget(store: ProfileStore, name: str) -> int:
    removed = store.forget(name)
    if not removed:
        print(f"gnost: no profile named '{name}'", file=sys.stderr)
        return int(ExitCode.USAGE)
    print(f"Forgot {removed} profile(s) named '{name}'.")
    return int(ExitCode.OK)
