"""The quality skill: what GNOST flags, in the words an agent needs to avoid it.

Rules for JS, TS, Java and Go come from the rule registry, so they cannot drift from `analyze`.
Python is checked by external tools, so its few lines are written here and pinned by a test.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from gnost.analysis.core.models import SeverityLevel
from gnost.analysis.languages import AnalysisLanguages
from gnost.analysis.rules import Rule, RuleRegistry, RuleSettings, default_registry
from gnost.ci.scorecard import ScoreCard
from gnost.skills.model import SkillDocument

LABELS = {"javascript": "JavaScript", "typescript": "TypeScript"}
RULES_PER_PROJECT = 5
RULES_PER_LANGUAGE = 6  # keeps the body under its line cap with all five languages
STYLE_LINE = (
    "- Docstrings and style (ruff): missing docstrings, long lines, unused imports. "
    "Low, but they add up."
)  # left out of the body when the project has its own style rules
PYTHON_LINES = (
    "- mypy (`gnost_check` with `full`): wrong return or argument types, undefined names and missing "
    "attributes are high. Fix the type; use `# type: ignore` only with a reason in a comment.",
    "- Complexity (radon): a function above 10 is flagged, above 20 is high. Split it.",
    "- Maintainability index: 10 or below is high, 10 to 20 is medium.",
    STYLE_LINE,
    "- Logging: functions that handle errors, check access or validate input should log. "
    "Logging coverage below 60% is high.",
)
HIGH_MYPY_CODES = (
    "return-value",
    "arg-type",
    "call-arg",
    "name-defined",
    "attr-defined",
    "assignment",
    "return",
    "has-type",
)  # a test checks these against the robustness analyzer


class QualitySkill:
    """Builds the quality skill for the languages a project uses."""

    name = "gnost-quality"

    def __init__(
        self,
        languages: Sequence[str] | None = None,
        registry: RuleRegistry | None = None,
        settings: RuleSettings | None = None,
        findings: Sequence[Mapping[str, Any]] | None = None,
        has_own_rules: bool = False,
    ) -> None:
        known = AnalysisLanguages.names()
        self.languages = [n for n in known if languages is None or n in languages]
        self.registry = registry or default_registry()
        self.settings = settings or RuleSettings()
        self.findings = findings or []
        self.has_own_rules = has_own_rules

    def build(self) -> SkillDocument:
        """The skill, with the full rule lists in its reference."""
        body = [
            *self._score(),
            *self._loop(),
            *self._limits(),
            *self._here(),
            *self._rules(),
        ]
        return SkillDocument(
            name=self.name,
            title="GNOST quality rules",
            description=(
                f"What GNOST flags in {_join(self.languages)} code. Use when writing or "
                "editing code here, and check what you change, so the project's GNOST score does not drop."
            ),
            refresh="gnost skill --kind quality",
            body=tuple(body),
            reference=tuple(self._reference()),
            paths=self._paths(),
        )

    def _paths(self) -> tuple[str, ...]:
        """File globs for the languages (sorted, so output is stable)."""
        extensions = AnalysisLanguages(self.languages).extensions()
        return tuple(f"**/*{ext}" for ext in sorted(extensions))

    def _score(self) -> list[str]:
        """How the score works."""
        weights = ScoreCard.SEVERITY_WEIGHTS
        costs = ", ".join(f"{level.value} {weights[level]}" for level in SeverityLevel)
        return [
            "GNOST scores this code from 0 to 10 (`gnost analyze`). The score falls with the number of "
            "findings per 1,000 lines.",
            f"A finding costs: {costs}. One high finding costs as much as six low ones, so fix the "
            "high ones first.",
            "",
        ]

    def _loop(self) -> list[str]:
        """Check once per task, not after every edit; `full` when type errors cost the most."""
        full = (
            " Use `full`: type errors cost the most here." if self._types_cost() else ""
        )
        return [
            "## The loop",
            "1. When the task is done, call `gnost_check` (MCP) once on each file you changed, "
            f"or run `gnost analyze <file>`.{full}",
            "2. Fix every new finding. Do not silence a rule just to pass it.",
            "3. `gnost_rules` lists every rule with its fix.",
            "No GNOST tools here? Skip the loop; fix mypy errors and split functions above complexity 10.",
            "",
        ]

    def _types_cost(self) -> bool:
        """True when a mypy rule is among the ones this project loses most to."""
        mypy = {
            f.get("rule_id")
            for f in self.findings
            if "mypy_level" in (f.get("extra_data") or {})
        }
        costly = _costly_findings(self.findings)[:RULES_PER_PROJECT]
        return any(rule in mypy for rule, *_ in costly)

    def _limits(self) -> list[str]:
        """The thresholds of the rule-engine languages."""
        if not self._rule_languages():
            return []
        s = self.settings
        return [
            f"## Limits ({', '.join(map(_label, self._rule_languages()))})",
            f"Functions up to {s.max_function_lines} lines, complexity {s.max_complexity}, nesting "
            f"{s.max_nesting}, {s.max_parameters} parameters; files up to {s.max_file_lines} lines, "
            f"classes {s.max_class_methods} methods, lines {s.max_line_length} characters.",
            "",
        ]

    def _here(self) -> list[str]:
        """The rules this project breaks most, from its last `gnost analyze`."""
        costly = _costly_findings(self.findings)[:RULES_PER_PROJECT]
        if not costly:
            return []
        return [
            "## Costing the most in this project (last `gnost analyze`)",
            *(
                f"- {rule}: {count} findings (weight {cost:.1f}). {fix}".rstrip()
                for rule, count, cost, fix in costly
            ),
            "",
        ]

    def _rules(self) -> list[str]:
        """The costliest rules of each language."""
        lines: list[str] = []
        for language in self.languages:
            lines.append(f"## {_label(language)}: what costs the most")
            if language == "python":
                lines.extend(
                    line
                    for line in PYTHON_LINES
                    if not (self.has_own_rules and line == STYLE_LINE)
                )
            else:
                top = _by_cost(self.registry.rules_for(language))[:RULES_PER_LANGUAGE]
                lines.extend(_rule_line(rule) for rule in top)
            lines.append("")
        return lines[:-1] if lines else lines

    def _reference(self) -> list[str]:
        """Every rule, for the reference file."""
        lines = ["# GNOST rules, in full", ""]
        for language in self.languages:
            lines.append(f"## {_label(language)}")
            if language == "python":
                lines.extend(PYTHON_LINES)
            else:
                rules = _by_cost(self.registry.rules_for(language))
                lines.extend(_rule_line(rule, analyzer=True) for rule in rules)
            lines.append("")
        return lines

    def _rule_languages(self) -> list[str]:
        """The covered languages that use the rule engine (not Python)."""
        return [n for n in self.languages if n != "python"]


ENVIRONMENT_RULES = frozenset(
    {"import-not-found", "import-untyped"}
)  # a missing venv, not code


def _costly_findings(
    findings: Sequence[Mapping[str, Any]],
) -> list[tuple[str, int, float, str]]:
    """(rule, count, summed weight, fix) per rule, the most costly first."""
    weights = {level.value: w for level, w in ScoreCard.SEVERITY_WEIGHTS.items()}
    groups: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for finding in findings:
        rule = finding.get("rule_id") or finding.get("title") or "unknown"
        if rule not in ENVIRONMENT_RULES:
            groups[rule].append(finding)
    rows = [
        (
            rule,
            len(items),
            sum(
                weights.get(str(f.get("severity")), ScoreCard.UNKNOWN_WEIGHT)
                for f in items
            ),
            next(
                (
                    f["remediation_guidance"]
                    for f in items
                    if f.get("remediation_guidance")
                ),
                "",
            ),
        )
        for rule, items in groups.items()
    ]
    return sorted(rows, key=lambda row: (-row[2], row[0]))


def _join(languages: Sequence[str]) -> str:
    """Language names as prose: `A, B and C`."""
    names = [_label(n) for n in languages]
    return " and ".join([", ".join(names[:-1]), names[-1]] if len(names) > 1 else names)


def _label(language: str) -> str:
    """The display name of a language."""
    return LABELS.get(language, language.capitalize())


def _by_cost(rules: Iterable[Rule]) -> list[Rule]:
    """Rules with the costliest severity first."""
    weights = ScoreCard.SEVERITY_WEIGHTS
    return sorted(rules, key=lambda r: (-weights[r.severity], r.id))


def _rule_line(rule: Rule, analyzer: bool = False) -> str:
    """One rule as a bullet; the reference adds its analyzer."""
    tag = f"{rule.severity.value}, {rule.analyzer}" if analyzer else rule.severity.value
    return f"- {rule.id} [{tag}]: {rule.title}. {rule.remediation}"
