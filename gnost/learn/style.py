"""The style a developer has learned: their own profiles, merged and turned into rules."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace

from gnost.learn.merge import MergedStyle, merge_profiles
from gnost.learn.model import StyleProfile
from gnost.learn.rules import StyleRules, derive_rules, is_library
from gnost.learn.store import ProfileStore

MERGED_ROLES = ("me", "blend")  # the roles that make your style


def learned_rules(
    store: ProfileStore | None = None,
    project: str | None = None,
    tooling: Mapping[str, str] | None = None,
) -> StyleRules | None:
    """The rules of the profiles marked "me" or "blend", or None when nothing of theirs was learned.

    `project` is the id of the repository the skill is written for: only its own agent patterns
    are used, and a library choice only if that repository uses that kind of library. When that
    repository was learned as a reference, its own style is used alone. `tooling` is what its own
    config declares; it replaces the tooling the profiles agree on.
    """
    profiles = (store or ProfileStore()).load().profiles
    own = next((p for p in profiles if project and p.repo_id == project), None)
    if own is not None and own.role != "me":
        return derive_rules(_for_project(merge_profiles([own]), own, tooling))
    mine = [p for p in profiles if p.role in MERGED_ROLES]
    if not mine:
        return None
    return derive_rules(_for_project(merge_profiles(mine), own, tooling))


def _for_project(
    merged: MergedStyle, own: StyleProfile | None, tooling: Mapping[str, str] | None
) -> MergedStyle:
    """The merged style without what belongs to other repositories, with the project's tooling."""
    if tooling:
        merged = replace(merged, tooling=dict(tooling))
    if own is None:
        return replace(
            merged, patterns=()
        )  # a personal skill has no repository's patterns
    unused = [
        group
        for group in merged.options
        if is_library(group) and not own.counts.groups.get(group)
    ]
    return replace(
        merged,
        options={g: o for g, o in merged.options.items() if g not in unused},
        cases={g: c for g, c in merged.cases.items() if g not in unused},
        patterns=own.patterns,
    )
