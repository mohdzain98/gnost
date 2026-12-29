"""Style counts of one Python or ECMAScript file: how it names, documents, types and structures code.

Every measurement is a count per choice (`naming.function`: snake 12, camel 1), so counts from
many files and repositories merge by adding. Only counts are kept, never source text.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class StyleCounts:
    """Counts per option, grouped by the question they answer (`typehints.optional`)."""

    groups: Mapping[str, Mapping[str, int]]

    def to_dict(self) -> dict[str, dict[str, int]]:
        """The JSON form, sorted so the same counts give the same text."""
        return {g: dict(sorted(o.items())) for g, o in sorted(self.groups.items())}


def merge_counts(parts: Iterable[StyleCounts]) -> StyleCounts:
    """The sum of many counts."""
    total: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for part in parts:
        for group, options in part.groups.items():
            for option, count in options.items():
                total[group][option] += count
    return StyleCounts({g: dict(o) for g, o in total.items()})
