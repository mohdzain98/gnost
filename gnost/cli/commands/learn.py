"""`gnost learn`: learn the style of a repository and keep its counts in `~/.gnost/.learn/`.

`gnost learn .` adds a repository of yours, named by its folder; `gnost learn URL` learns someone
else's as a reference. Files are only parsed, never run, and only counts are kept.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from gnost.analysis.languages import AnalysisLanguages
from gnost.ci.exit_codes import ExitCode
from gnost.cli.commands.analysis import Analysis
from gnost.cli.commands.onboard import resolve_repo_root
from gnost.config.settings import ConfigError, load_config
from gnost.learn import (
    ProfileStore,
    StyleProfile,
    read_counts,
    read_score,
    read_tooling,
    repo_id,
)
from gnost.vcs.git import GitError, GitRunner


def run(
    path: str = ".",
    name: str | None = None,
    list_only: bool = False,
    forget: str | None = None,
    remote: bool = False,
    source: str | None = None,
    slug: str | None = None,
) -> int:
    """Learn a repository, list the profiles or forget one; returns an exit code."""
    store = ProfileStore()
    if forget is not None:
        return _forget(store, forget)
    if list_only:
        return _list(store)
    return _learn(store, Path(path), name, remote, source, slug)


def _learn(
    store: ProfileStore,
    path: Path,
    name: str | None,
    remote: bool,
    source: str | None,
    slug: str | None,
) -> int:
    if not path.is_dir():
        print(f"gnost: not a folder: {path}", file=sys.stderr)
        return int(ExitCode.USAGE)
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
    counts, used = read_counts(files, root)
    if not used:
        print("gnost: no Python files to learn from", file=sys.stderr)
        return int(ExitCode.USAGE)
    reference = remote or name is not None
    profile = StyleProfile(
        name=name or (slug if remote and slug else root.name),
        role="reference" if reference else "me",
        repo_id=repo_id(source or _address(root)),
        files=used,
        score=None if remote else read_score(root, output_dir),
        counts=counts,
        tooling=read_tooling(root),
        learned=date.today().isoformat(),
    )
    store.save(profile)
    _report(profile)
    return int(ExitCode.OK)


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
    print("  Only counts were kept (no code). Use: gnost skill --kind style")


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
