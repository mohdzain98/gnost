"""From merged counts to style rules: a choice becomes a rule only when it is clearly dominant.

A choice needs at least 80% of the cases and at least 20 cases. Habits that go against a GNOST
quality rule are listed as conflicts instead (quality wins). Sizes are described, not decided.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from gnost.learn.merge import MergedStyle
from gnost.learn.model import AgentPattern

MIN_SHARE = 0.8
MIN_CASES = 20
MIN_CASES_LIBRARY = 5  # a library choice is counted once per file, so it is rarer
PERCENTILES = (50, 90)
SIZES = {
    "function.lines": "Functions are usually about {p50} lines long; 90% are under {p90}.",
    "function.params": "Functions usually take {p50} parameter(s); 90% take {p90} or fewer.",
    "file.lines": "Files are usually about {p50} lines; 90% are under {p90}.",
}

TEXT = {
    ("naming.function", "snake"): "Name functions and methods in snake_case.",
    ("naming.function", "camel"): "Name functions and methods in camelCase.",
    ("naming.class", "pascal"): "Name classes in PascalCase.",
    ("naming.constant", "upper"): "Write module constants in UPPER_SNAKE_CASE.",
    (
        "docstring.coverage",
        "present",
    ): "Give every public function, method and class a docstring.",
    (
        "docstring.style",
        "google",
    ): "Write docstrings in Google style (`Args:`, `Returns:`).",
    (
        "docstring.style",
        "numpy",
    ): "Write docstrings in NumPy style (`Parameters` with a dashed line).",
    (
        "docstring.style",
        "rest",
    ): "Write docstrings in reST style (`:param x:`, `:returns:`).",
    (
        "docstring.style",
        "plain",
    ): "Write docstrings as plain prose, without parameter sections.",
    ("typehints.params", "annotated"): "Annotate every parameter with a type.",
    ("typehints.returns", "annotated"): "Annotate return types, including `-> None`.",
    (
        "typehints.optional",
        "x_or_none",
    ): "Write optional types as `X | None`, not `Optional[X]`.",
    ("typehints.optional", "Optional"): "Write optional types as `Optional[X]`.",
    (
        "typehints.generics",
        "builtin",
    ): "Use builtin generics (`list[str]`, `dict[str, int]`), not `typing.List`.",
    (
        "typehints.generics",
        "typing",
    ): "Use the `typing` aliases (`List[str]`, `Dict[str, int]`).",
    (
        "imports.future_annotations",
        "present",
    ): "Start each module with `from __future__ import annotations`.",
    ("errors.except", "specific"): "Catch specific exceptions, never everything.",
    (
        "errors.raise_in_handler",
        "from",
    ): "When raising inside an `except` block, use `raise X from error`.",
    ("output.channel", "logging"): "Report through logging, not `print`.",
    ("strings.format", "fstring"): "Format strings with f-strings.",
    ("strings.format", "format"): "Format strings with `.format()`.",
    ("strings.format", "percent"): "Format strings with `%`.",
    (
        "tests.framework",
        "pytest",
    ): "Write tests with pytest: plain functions and fixtures.",
    ("tests.framework", "unittest"): "Write tests with `unittest.TestCase`.",
}
CONFLICTS = {  # a dominant habit GNOST flags: what it flags, and what to do
    (
        "docstring.coverage",
        "missing",
    ): "You often skip docstrings; GNOST flags missing ones. Add them.",
    (
        "typehints.params",
        "bare",
    ): "You often leave parameters untyped; mypy flags that. Annotate them.",
    (
        "typehints.returns",
        "bare",
    ): "You often leave return types out; mypy flags that. Annotate them.",
    (
        "errors.except",
        "bare",
    ): "You often write a bare `except`; GNOST flags it. Catch a specific exception.",
    (
        "errors.except",
        "broad",
    ): "You often catch `Exception`; GNOST flags broad handlers. Catch what you can handle.",
    (
        "output.channel",
        "print",
    ): "You often use `print`; GNOST's observability rules want logging. Use logging.",
}


@dataclass(frozen=True)
class StyleRule:
    """One rule, with the evidence it stands on."""

    text: str
    share: float
    cases: int


@dataclass(frozen=True)
class StyleRules:
    """What `derive_rules` found: rules, conflicts with quality, sizes, tooling and what it left out."""

    rules: tuple[StyleRule, ...]
    conflicts: tuple[StyleRule, ...]
    sizes: tuple[str, ...]
    tooling: tuple[str, ...]
    left_out: int  # groups with enough cases but no clearly dominant choice
    profiles: int = 0  # how many repositories it was learned from
    patterns: tuple[AgentPattern, ...] = ()  # found by the user's agent, with evidence


def derive_rules(merged: MergedStyle) -> StyleRules:
    """The rules of a merged style, in a fixed order."""
    rules: list[StyleRule] = []
    conflicts: list[StyleRule] = []
    left_out = 0
    for group in sorted(merged.options):
        cases = merged.cases.get(group, 0)
        if group in SIZES or cases < _minimum(group):
            continue
        weighted = merged.options[group]
        option, share = _dominant(weighted)
        if (group, option) in CONFLICTS and share >= MIN_SHARE:
            conflicts.append(StyleRule(CONFLICTS[(group, option)], share, cases))
        elif share >= MIN_SHARE:
            text = _rule_text(group, option)
            if text:
                rules.append(StyleRule(text, share, cases))
        elif any(key[0] == group for key in (*TEXT, *CONFLICTS)):
            left_out += 1
    return StyleRules(
        tuple(rules),
        tuple(conflicts),
        tuple(_sizes(merged)),
        _tooling(merged.tooling),
        left_out,
        merged.profiles,
        merged.patterns,
    )


def _minimum(group: str) -> int:
    """How many cases a group needs before it can give a rule."""
    return MIN_CASES_LIBRARY if group.startswith("libs.") else MIN_CASES


def _dominant(weighted: Mapping[str, float]) -> tuple[str, float]:
    """The most counted option and its share of the weighted total."""
    items = sorted(weighted.items(), key=lambda kv: (-kv[1], kv[0]))
    total = sum(w for _, w in items)
    return (items[0][0], items[0][1] / total) if total else ("", 0.0)


def _rule_text(group: str, option: str) -> str:
    """The rule for a dominant option, or empty when there is none to write."""
    if group.startswith("libs."):
        return f"For {group.removeprefix('libs.')}, use {option}."
    return TEXT.get((group, option), "")


def _sizes(merged: MergedStyle) -> list[str]:
    """The size sentences, for the groups that have enough cases."""
    lines = []
    for group, template in SIZES.items():
        if merged.cases.get(group, 0) >= MIN_CASES:
            p50, p90 = (_percentile(merged.options[group], p) for p in PERCENTILES)
            lines.append(template.format(p50=p50, p90=p90))
    return lines


def _percentile(weighted: Mapping[str, float], percent: int) -> int:
    """The value below which `percent`% of the weighted counts fall."""
    values = sorted((int(k), w) for k, w in weighted.items())
    target = sum(w for _, w in values) * percent / 100
    running = 0.0
    for value, w in values:
        running += w
        if running >= target:
            return value
    return values[-1][0]


def _tooling(tooling: Mapping[str, str]) -> tuple[str, ...]:
    """The declared line length and mypy strictness as rules."""
    lines = []
    if "line_length" in tooling:
        tool = tooling.get("formatter", "the formatter")
        lines.append(f"Keep lines to {tooling['line_length']} characters ({tool}).")
    if "mypy_strict" in tooling:
        lines.append("mypy runs in strict mode here: type everything.")
    return tuple(lines)
