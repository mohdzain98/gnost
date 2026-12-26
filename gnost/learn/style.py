"""The style a developer has learned: their own profiles, merged and turned into rules."""

from __future__ import annotations

from gnost.learn.merge import merge_profiles
from gnost.learn.rules import StyleRules, derive_rules
from gnost.learn.store import ProfileStore


def learned_rules(store: ProfileStore | None = None) -> StyleRules | None:
    """The rules of the profiles marked "me", or None when nothing of theirs was learned."""
    mine = [p for p in (store or ProfileStore()).load().profiles if p.role == "me"]
    return derive_rules(merge_profiles(mine)) if mine else None
