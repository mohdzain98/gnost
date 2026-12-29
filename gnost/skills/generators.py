"""Which skills exist and how to build each from a `SkillContext`.

`GENERATORS` maps a kind to a function; a new skill is one entry. `all` leaves out the personal ones. `build_skills`
runs the chosen kinds: an explicit kind that cannot be built is an error, while `all` skips it and says why
(without a note for the ui skill of a project that has no UI code).
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from gnost.skills.model import SkillContext, SkillDocument, SkillError
from gnost.skills.project import ProjectSkill
from gnost.skills.quality import QualitySkill
from gnost.skills.style import StyleSkill
from gnost.skills.ui import UiSkill
from gnost.utils.layout import OutputLayout

ALL = "all"


def _quality(context: SkillContext) -> SkillDocument:
    """The quality skill for the project's languages and last findings."""
    return QualitySkill(
        context.languages,
        findings=context.findings,
        has_own_rules=bool(context.own_rules),
    ).build()


def _project(context: SkillContext) -> SkillDocument:
    """The project skill; needs the facts `gnost onboard` wrote."""
    if context.insights is None:
        raise SkillError("no analysis found; run `gnost onboard .` first")
    return ProjectSkill(
        context.insights, context.architecture, context.own_rules
    ).build()


def _style(context: SkillContext) -> SkillDocument:
    """The style skill; needs something learned with `gnost learn`."""
    if context.style is None:
        raise SkillError("nothing learned yet; run `gnost learn .` first")
    return StyleSkill(context.style).build()


def _ui(context: SkillContext) -> SkillDocument:
    """The ui skill; needs UI files (Tailwind classes or CSS) in the project."""
    if context.ui is None:
        raise SkillError("no UI code found (Tailwind classes or CSS) in this project")
    return UiSkill(context.ui).build()


GENERATORS: dict[str, Callable[[SkillContext], SkillDocument]] = {
    "quality": _quality,
    "project": _project,
    "style": _style,
    "ui": _ui,
}
PERSONAL = frozenset({"style"})  # your habits: written only when asked for by name
QUIET = frozenset(
    {"ui"}
)  # left out of `all` without a note when the project has no such code
KINDS = (ALL, *GENERATORS)


def read_insights(root: Path, output_dir: str | None = None) -> dict[str, Any] | None:
    """The parsed insights.json of a project, or None when `onboard` has not written one."""
    path = Path(OutputLayout(str(root), output_dir).insights_json)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def read_findings(
    root: Path, output_dir: str | None = None
) -> list[dict[str, Any]] | None:
    """The findings of the last `gnost analyze -o`, or None when there is no report."""
    path = Path(OutputLayout(str(root), output_dir).analysis_json)
    try:
        findings = json.loads(path.read_text(encoding="utf-8")).get("findings")
    except (OSError, ValueError, AttributeError):
        return None
    return findings if isinstance(findings, list) else None


def build_skills(
    kind: str, context: SkillContext
) -> tuple[list[SkillDocument], list[str]]:
    """The skills of `kind` and notes on those skipped; SkillError if a named one fails."""
    skills: list[SkillDocument] = []
    skipped: list[str] = []
    for name, generate in GENERATORS.items():
        if kind not in (ALL, name) or (kind == ALL and name in PERSONAL):
            continue
        try:
            skills.append(generate(context))
        except SkillError as exc:
            if kind != ALL:
                raise
            if name not in QUIET:
                skipped.append(f"{name} skill skipped: {exc}")
    return skills, skipped
