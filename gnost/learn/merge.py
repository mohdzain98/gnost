"""Merging profiles into one style: counts add up, each profile weighted by its GNOST score.

A repository that scores badly counts for less, so its habits do not outvote clean code.
Case counts stay raw, because "at least 20 cases" is about evidence, not quality.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from gnost.learn.model import AgentPattern, StyleProfile

UNSCORED_WEIGHT = 0.5  # a repository that was never analyzed
MIN_WEIGHT = 0.1  # even a very low score keeps a voice


@dataclass(frozen=True)
class MergedStyle:
    """Weighted counts per option, raw cases per group, agreed tooling and the profile count."""

    options: Mapping[str, Mapping[str, float]]
    cases: Mapping[str, int]
    tooling: Mapping[str, str]
    profiles: int
    patterns: tuple[AgentPattern, ...] = ()
    followed: int = 0  # how many of the profiles are ones you chose to follow (blend)


def weight(profile: StyleProfile) -> float:
    """How much a profile counts: its score over 10, between MIN_WEIGHT and 1."""
    if profile.score is None:
        return UNSCORED_WEIGHT
    return min(1.0, max(MIN_WEIGHT, profile.score / 10))


def merge_profiles(profiles: Iterable[StyleProfile]) -> MergedStyle:
    """Add the counts of every profile, weighted; keep only tooling they all agree on."""
    chosen = list(profiles)
    options: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    cases: dict[str, int] = defaultdict(int)
    for profile in chosen:
        factor = weight(profile)
        for group, counts in profile.counts.groups.items():
            for option, count in counts.items():
                options[group][option] += count * factor
                cases[group] += count
    return MergedStyle(
        {g: dict(o) for g, o in options.items()},
        dict(cases),
        _agreed(p.tooling for p in chosen),
        len(chosen),
        _patterns(chosen),
        sum(1 for p in chosen if p.role == "blend"),
    )


def _patterns(profiles: Iterable[StyleProfile]) -> tuple[AgentPattern, ...]:
    """The agent patterns of every profile, the same text once."""
    seen: dict[str, AgentPattern] = {}
    for profile in profiles:
        for pattern in profile.patterns:
            seen.setdefault(pattern.text, pattern)
    return tuple(seen.values())


def _agreed(settings: Iterable[Mapping[str, str]]) -> dict[str, str]:
    """The settings every profile that sets them sets to the same value."""
    seen: dict[str, set[str]] = defaultdict(set)
    for given in settings:
        for key, value in given.items():
            seen[key].add(value)
    return {k: next(iter(v)) for k, v in sorted(seen.items()) if len(v) == 1}
