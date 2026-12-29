"""The style skill: the developer's own conventions, learned by `gnost learn`.

Short imperative rules, each with its evidence. Habits that GNOST's quality rules flag are
listed apart, with quality winning. Conventions that do not fit the body go to the reference.
"""

from __future__ import annotations

from gnost.learn import AgentPattern, StyleRule, StyleRules
from gnost.skills.model import MAX_BODY_LINES, SkillDocument, SkillError

FIXED_LINES = 14  # what the body spends besides the conventions list


class StyleSkill:
    """Builds the style skill from derived style rules."""

    name = "gnost-style"

    def __init__(self, rules: StyleRules) -> None:
        self.rules = rules

    def build(self) -> SkillDocument:
        """The skill; raises SkillError when nothing clear was learned."""
        found = self.rules
        if not (
            found.rules
            or found.conflicts
            or found.sizes
            or found.tooling
            or found.patterns
        ):
            raise SkillError(
                "no clear conventions yet; learn more code (a convention needs 20 cases)"
            )
        room = (
            MAX_BODY_LINES
            - FIXED_LINES
            - len(found.conflicts)
            - len(found.sizes)
            - len(found.patterns)
        )
        shown, more = found.rules[: max(room, 0)], found.rules[max(room, 0) :]
        body = [
            *self._intro(),
            *_section("Conventions", [_line(r) for r in shown]),
            *_section(
                "Patterns found across the code", [_pattern(p) for p in found.patterns]
            ),
            *_section("Sizes", list(found.sizes)),
            *_section("Tooling", list(found.tooling)),
            *_section(
                "Where your habits and GNOST's rules disagree (quality wins)",
                [f"- {r.text}" for r in found.conflicts],
            ),
        ]
        return SkillDocument(
            name=self.name,
            title="Your coding style",
            description=(
                f"The developer's own {_names(found.languages)} conventions, learned from "
                f"their repositories. Use when writing or editing {_names(found.languages)} code."
            ),
            refresh="gnost skill --kind style",
            body=tuple(body[:-1] if body and body[-1] == "" else body),
            reference=tuple(_reference(more)),
            paths=_paths(found.languages),
        )

    def _intro(self) -> list[str]:
        found = self.rules
        return [
            f"Your habits, learned by `gnost learn` from {_sources(found)}. A "
            "convention appears only when at least 80% of its cases agree over at least 20 cases"
            + (
                f"; {found.left_out} less clear ones are left out."
                if found.left_out
                else "."
            ),
            "Precedence: this project's own rules, then GNOST's quality rules, then this style.",
            "",
        ]


def _reference(more: tuple[StyleRule, ...]) -> list[str]:
    """The conventions that did not fit the body."""
    if not more:
        return []
    return ["# More conventions", "", *(_line(rule) for rule in more)]


def _line(rule: StyleRule) -> str:
    return f"- {rule.text} ({rule.share:.0%} of {rule.cases:,})"


def _pattern(pattern: AgentPattern) -> str:
    """A pattern with its first place of evidence."""
    first = pattern.evidence[0]
    return f"- {pattern.text} ({first.file}:{first.line})"


def _section(title: str, lines: list[str]) -> list[str]:
    return [f"## {title}", *lines, ""] if lines else []


LANGUAGE_NAMES = {"python": "Python", "javascript": "JavaScript and TypeScript"}
LANGUAGE_PATHS = {
    "python": ("**/*.py",),
    "javascript": ("**/*.js", "**/*.jsx", "**/*.mjs", "**/*.ts", "**/*.tsx"),
}


def _names(languages: tuple[str, ...]) -> str:
    """The languages in words; Python when the rules do not say."""
    return " and ".join(LANGUAGE_NAMES[x] for x in (languages or ("python",)))


def _paths(languages: tuple[str, ...]) -> tuple[str, ...]:
    """The files the skill applies to."""
    return tuple(p for x in (languages or ("python",)) for p in LANGUAGE_PATHS[x])


def _sources(found: StyleRules) -> str:
    """How many repositories the style comes from, and how many of them you follow."""
    noun = "repository" if found.profiles == 1 else "repositories"
    if not found.followed:
        return f"{found.profiles} {noun}"
    own = found.profiles - found.followed
    return (
        f"{own} of your repositories and {found.followed} you chose to follow"
        if own
        else f"{found.followed} {'repository' if found.followed == 1 else 'repositories'} you chose to follow"
    )
