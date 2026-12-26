"""The style a developer has learned: their own profiles, merged and turned into rules."""

from __future__ import annotations

from dataclasses import replace

from gnost.learn.merge import MergedStyle, merge_profiles
from gnost.learn.model import StyleProfile
from gnost.learn.rules import StyleRules, derive_rules
from gnost.learn.store import ProfileStore

LIBRARY_PREFIX = "libs."


def learned_rules(
    store: ProfileStore | None = None, project: str | None = None
) -> StyleRules | None:
    """The rules of the profiles marked "me", or None when nothing of theirs was learned.

    `project` is the id of the repository the skill is written for: only its own agent patterns
    are used, and a library choice only if that repository uses that kind of library.
    """
    mine = [p for p in (store or ProfileStore()).load().profiles if p.role == "me"]
    if not mine:
        return None
    own = next((p for p in mine if project and p.repo_id == project), None)
    return derive_rules(_for_project(merge_profiles(mine), own))


def _for_project(merged: MergedStyle, own: StyleProfile | None) -> MergedStyle:
    """The merged style without what belongs to other repositories."""
    if own is None:
        return replace(
            merged, patterns=()
        )  # a personal skill has no repository's patterns
    unused = [
        group
        for group in merged.options
        if group.startswith(LIBRARY_PREFIX) and not own.counts.groups.get(group)
    ]
    return replace(
        merged,
        options={g: o for g, o in merged.options.items() if g not in unused},
        cases={g: c for g, c in merged.cases.items() if g not in unused},
        patterns=own.patterns,
    )
