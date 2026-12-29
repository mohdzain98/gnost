"""The style profile: what `gnost learn` keeps about one repository, and nothing else.

Only counts per choice, the repository's GNOST score and a few tooling settings. A profile
is validated when it is read, so a damaged file is reported and never trusted.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass

from gnost.facts import StyleCounts

SCHEMA_VERSION = 1
ROLES = ("me", "blend", "reference")
ID_LENGTH = 12


class ProfileError(Exception):
    """A profile file is damaged or not a style profile."""


@dataclass(frozen=True)
class Evidence:
    """A place in the learned repository that shows a pattern."""

    file: str
    line: int


@dataclass(frozen=True)
class AgentPattern:
    """A pattern the user's agent found, with its evidence; its source is always the agent."""

    text: str
    area: str
    evidence: tuple[Evidence, ...]

    def to_dict(self) -> dict[str, object]:
        """The JSON form."""
        return {
            "text": self.text,
            "area": self.area,
            "evidence": [{"file": e.file, "line": e.line} for e in self.evidence],
            "source": "agent",
        }

    @classmethod
    def from_dict(cls, data: object) -> AgentPattern:
        """Read a stored pattern; raises ProfileError saying what is wrong."""
        if not isinstance(data, dict):
            raise ProfileError("a pattern must be an object")
        raw = data.get("evidence")
        if not isinstance(raw, list) or not raw:
            raise ProfileError("a pattern needs evidence")
        evidence = tuple(
            Evidence(_text(item, "file"), _count(item.get("line"), "line"))
            for item in raw
            if isinstance(item, dict)
        )
        if len(evidence) != len(raw):
            raise ProfileError("evidence must be objects")
        return cls(_text(data, "text"), _text(data, "area"), evidence)


@dataclass(frozen=True)
class StyleProfile:
    """One learned repository: `role` is "me" (your code), "blend" (one you follow) or "reference"."""

    name: str
    role: str
    repo_id: str
    files: int
    score: float | None  # GNOST final score 0..10, when the repository was analyzed
    counts: StyleCounts
    tooling: Mapping[str, str]
    learned: str  # ISO date
    patterns: tuple[
        AgentPattern, ...
    ] = ()  # found by the user's agent (`learn --agent`)

    def to_dict(self) -> dict[str, object]:
        """The JSON form (sorted, so the same profile gives the same file)."""
        data: dict[str, object] = {
            "schema_version": SCHEMA_VERSION,
            "name": self.name,
            "role": self.role,
            "repo_id": self.repo_id,
            "files": self.files,
            "score": self.score,
            "learned": self.learned,
            "tooling": dict(sorted(self.tooling.items())),
            "counts": self.counts.to_dict(),
        }
        if self.patterns:
            data["patterns"] = [p.to_dict() for p in self.patterns]
        return data

    @classmethod
    def from_dict(cls, data: object) -> StyleProfile:
        """Read a profile; raises ProfileError saying what is wrong."""
        if not isinstance(data, dict):
            raise ProfileError("a profile must be a JSON object")
        if data.get("schema_version") != SCHEMA_VERSION:
            raise ProfileError(
                f"unsupported schema_version {data.get('schema_version')!r}"
            )
        role = data.get("role")
        if role not in ROLES:
            raise ProfileError(f"role must be one of {', '.join(ROLES)}")
        score = data.get("score")
        if score is not None and not _is_number(score):
            raise ProfileError("score must be a number or null")
        return cls(
            name=_text(data, "name"),
            role=str(role),
            repo_id=_text(data, "repo_id"),
            files=_count(data.get("files"), "files"),
            score=float(score) if score is not None else None,
            counts=StyleCounts(_groups(data.get("counts"))),
            tooling=_strings(data.get("tooling", {})),
            learned=_text(data, "learned"),
            patterns=_patterns(data.get("patterns", [])),
        )


def repo_id(source: str) -> str:
    """A stable id for a repository: a hash of its address or absolute path."""
    normal = re.sub(r"(\.git)?/*$", "", source.strip().lower())
    return hashlib.sha256(normal.encode("utf-8")).hexdigest()[:ID_LENGTH]


def _is_number(value: object) -> bool:
    """True for an int or float (a bool is not a number here)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _text(data: Mapping[str, object], key: str) -> str:
    """A required non-empty text field."""
    value = data.get(key)
    if not isinstance(value, str) or not value:
        raise ProfileError(f"{key} must be a non-empty text")
    return value


def _count(value: object, label: str) -> int:
    """A whole number of at least 0."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ProfileError(f"{label} must be a whole number of at least 0")
    return value


def _strings(value: object) -> dict[str, str]:
    """A mapping of text to text."""
    if not isinstance(value, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in value.items()
    ):
        raise ProfileError("tooling must map text to text")
    return dict(value)


def _patterns(value: object) -> tuple[AgentPattern, ...]:
    """The stored agent patterns."""
    if not isinstance(value, list):
        raise ProfileError("patterns must be a list")
    return tuple(AgentPattern.from_dict(item) for item in value)


def _groups(value: object) -> dict[str, dict[str, int]]:
    """The counts object: groups of options with whole-number counts."""
    if not isinstance(value, dict):
        raise ProfileError("counts must be an object of groups")
    groups: dict[str, dict[str, int]] = {}
    for group, options in value.items():
        if not isinstance(options, dict):
            raise ProfileError(f"counts.{group} must be an object of counts")
        groups[str(group)] = {
            str(option): _count(n, f"counts.{group}.{option}")
            for option, n in options.items()
        }
    return groups
