"""`gnost learn`: learn the style of a repository and keep its counts in `~/.gnost/.learn/`.

`gnost learn .` adds a repository of yours, named by its folder; `gnost learn URL` learns someone
else's as a reference. Files are only parsed, never run, and only counts are kept.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from dataclasses import dataclass, replace

from gnost.agents import AgentAdapter, AgentError, AgentRunner, AgentSettings
from gnost.analysis.languages import AnalysisLanguages
from gnost.ci.exit_codes import ExitCode
from gnost.cli.commands.analysis import Analysis
from gnost.cli.commands.onboard import resolve_repo_root
from gnost.config.settings import ConfigError, load_config
from gnost.facts import StyleCounts, merge_counts
from gnost.learn import (
    PatternFinder,
    PatternResult,
    ProfileStore,
    StyleProfile,
    build_request,
    closest_to_typical,
    derive_rules,
    merge_profiles,
    read_parts,
    read_score,
    read_sent_file,
    read_tooling,
    repo_id,
)
from gnost.vcs.git import GitError, GitRunner

DEFAULT_MAX_FILES = 10  # files sent to the agent


@dataclass(frozen=True)
class LearnOptions:
    """What the command line asked for besides the folder.

    `agent` is None for no agent, "" for the saved choice, or an agent name.
    """

    name: str | None = None
    list_only: bool = False
    forget: str | None = None
    remote: bool = False
    source: str | None = None
    slug: str | None = None
    agent: str | None = None
    max_files: int = DEFAULT_MAX_FILES


def run(path: str = ".", options: LearnOptions | None = None) -> int:
    """Learn a repository, list the profiles or forget one; returns an exit code."""
    options = options or LearnOptions()
    store = ProfileStore()
    if options.forget is not None:
        return _forget(store, options.forget)
    if options.list_only:
        return _list(store)
    adapter = None
    if options.agent is not None:
        try:
            adapter = AgentSettings().resolve(options.agent, options.remote)
        except AgentError as exc:
            print(f"gnost: {exc}", file=sys.stderr)
            return int(ExitCode.USAGE)
    return _learn(store, Path(path), options, adapter)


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
        str(root), exclude=exclude, languages=AnalysisLanguages(["python"])
    )
    parts = read_parts(files, root)
    if not parts:
        print("gnost: no Python files to learn from", file=sys.stderr)
        return int(ExitCode.USAGE)
    counts = merge_counts(part for _, part in parts)
    reference = remote or options.name is not None
    profile = StyleProfile(
        name=options.name or (options.slug if remote and options.slug else root.name),
        role="reference" if reference else "me",
        repo_id=repo_id(options.source or _address(root)),
        files=len(parts),
        score=None if remote else read_score(root, output_dir),
        counts=counts,
        tooling=read_tooling(root),
        learned=date.today().isoformat(),
    )
    problem = ""
    if adapter is not None:
        try:
            result = _find_patterns(adapter, profile, parts, root, options.max_files)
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


def _find_patterns(
    adapter: AgentAdapter,
    profile: StyleProfile,
    parts: list[tuple[str, StyleCounts]],
    root: Path,
    max_files: int,
) -> PatternResult:
    """Ask the agent about representative files; the result holds kept and dropped patterns."""
    measured = [r.text for r in derive_rules(merge_profiles([profile])).rules]
    sent = []
    for path in closest_to_typical(parts, profile.counts, max_files * 2):
        item = read_sent_file(path, root)
        if item is not None:
            sent.append(item)
        if len(sent) == max_files:
            break
    request = build_request(measured, sent)
    print(
        f"Sending {len(request.files)} files (about {request.tokens:,} tokens) to "
        f"{adapter.name}, which keeps them under your own account. Waiting for its answer..."
    )
    return PatternFinder(AgentRunner(adapter)).find(request)


def _show_verdicts(result: PatternResult) -> None:
    """Print what the agent proposed: each pattern kept, and each dropped with its reason."""
    total = len(result.kept) + len(result.dropped)
    print(
        f"The agent proposed {total} patterns; {len(result.kept)} passed GNOST's checks."
    )
    for pattern in result.kept:
        places = ", ".join(f"{e.file}:{e.line}" for e in pattern.evidence)
        print(f"  kept     [{pattern.area}] {pattern.text} ({places})")
    for item in result.dropped:
        print(
            f"  dropped  {item.text or '(no text)'}\n           because {item.reason}"
        )


def _report(profile: StyleProfile) -> None:
    score = (
        f"GNOST score {profile.score:.1f}"
        if profile.score is not None
        else "not analyzed"
    )
    print(
        f"Learned {profile.files} Python files as '{profile.name}' ({profile.role}; {score})."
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


def _address(root: Path) -> str:
    """The repository's `origin` address, or its path when it has none."""
    try:
        return GitRunner().run(
            ["config", "--get", "remote.origin.url"], str(root)
        ).strip() or str(root)
    except GitError:
        return str(root)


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


def _forget(store: ProfileStore, name: str) -> int:
    removed = store.forget(name)
    if not removed:
        print(f"gnost: no profile named '{name}'", file=sys.stderr)
        return int(ExitCode.USAGE)
    print(f"Forgot {removed} profile(s) named '{name}'.")
    return int(ExitCode.OK)
