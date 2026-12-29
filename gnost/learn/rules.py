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
    "es.function.lines": "JavaScript and TypeScript functions are usually about {p50} lines long; 90% are under {p90}.",
    "es.function.params": "JavaScript and TypeScript functions usually take {p50} parameter(s); 90% take {p90} or fewer.",
    "es.file.lines": "JavaScript and TypeScript files are usually about {p50} lines; 90% are under {p90}.",
}
JS = "In JavaScript and TypeScript"
TS = "In TypeScript"
ES_TEXT = {
    ("es.naming.function", "camel"): f"{JS}, name functions and methods in camelCase.",
    ("es.naming.function", "snake"): f"{JS}, name functions and methods in snake_case.",
    ("es.naming.class", "pascal"): f"{JS}, name classes in PascalCase.",
    ("es.naming.constant", "upper"): f"{JS}, write constants in UPPER_SNAKE_CASE.",
    ("es.naming.constant", "camel"): f"{JS}, write constants in camelCase.",
    ("es.naming.file", "kebab"): f"{JS}, name files in kebab-case.",
    ("es.naming.file", "camel"): f"{JS}, name files in camelCase.",
    ("es.naming.file", "pascal"): f"{JS}, name files in PascalCase.",
    ("es.naming.file", "snake"): f"{JS}, name files in snake_case.",
    (
        "es.imports.module",
        "esm",
    ): f"{JS}, import with ES modules (`import`), not `require`.",
    (
        "es.imports.module",
        "require",
    ): f"{JS}, load modules with `require`, not `import`.",
    (
        "es.imports.type_only",
        "statement",
    ): f"{TS}, import types with `import type {{ X }}`.",
    (
        "es.imports.type_only",
        "inline",
    ): f"{TS}, mark type imports inline: `import {{ type X }}`.",
    ("es.exports", "named"): f"{JS}, prefer named exports to default exports.",
    ("es.exports", "default"): f"{JS}, prefer default exports.",
    (
        "es.types.declaration",
        "interface",
    ): f"{TS}, declare object types with `interface`.",
    ("es.types.declaration", "type"): f"{TS}, declare object types with `type`.",
    ("es.types.any", "unknown"): f"{TS}, use `unknown` instead of `any`.",
    (
        "es.types.params",
        "annotated",
    ): f"{TS}, annotate every parameter of a named function.",
    (
        "es.types.returns",
        "annotated",
    ): f"{TS}, annotate the return type of named functions.",
    ("es.errors.catch", "typed"): f"{TS}, type caught errors (`catch (e: unknown)`).",
    ("es.errors.throw", "error_class"): f"{JS}, throw `Error` objects, never strings.",
    ("es.output.channel", "logger"): f"{JS}, report through a logger, not `console`.",
    ("es.strings.format", "template"): f"{JS}, build strings with template literals.",
    ("es.strings.format", "concat"): f"{JS}, build strings with `+`.",
    ("es.tests.framework", "jest"): f"{JS}, write tests with Jest.",
    ("es.tests.framework", "vitest"): f"{JS}, write tests with Vitest.",
    ("es.tests.framework", "mocha"): f"{JS}, write tests with Mocha.",
    ("es.tests.framework", "node_test"): f"{JS}, write tests with `node:test`.",
    ("es.tests.framework", "ava"): f"{JS}, write tests with AVA.",
}
ES_CONFLICTS = {
    (
        "es.types.any",
        "any",
    ): "You often write `any`; GNOST flags it. Use `unknown` or a real type.",
    (
        "es.types.params",
        "bare",
    ): "You often leave TypeScript parameters untyped; GNOST flags that. Annotate them.",
    (
        "es.types.returns",
        "bare",
    ): "You often leave TypeScript return types out. Annotate them.",
    (
        "es.errors.catch",
        "empty",
    ): "You often leave `catch` blocks empty; GNOST flags swallowed errors. Handle or rethrow.",
    ("es.errors.throw", "string"): "You often throw strings; throw an `Error` instead.",
    (
        "es.output.channel",
        "console",
    ): "You often use `console`; GNOST's observability rules want a logger.",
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

TEXT.update(ES_TEXT)
CONFLICTS.update(ES_CONFLICTS)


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
    languages: tuple[str, ...] = ()  # what the counts cover: python, javascript
    followed: int = 0  # how many of `profiles` are repositories you chose to follow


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
        _languages(merged.options),
        merged.followed,
    )


def is_library(group: str) -> bool:
    """True for a library-choice group (`libs.http`, `es.libs.http`)."""
    return group.startswith(("libs.", "es.libs."))


def _minimum(group: str) -> int:
    """How many cases a group needs before it can give a rule."""
    return MIN_CASES_LIBRARY if is_library(group) else MIN_CASES


def _languages(options: Mapping[str, Mapping[str, float]]) -> tuple[str, ...]:
    """The languages the counts come from, by their group prefix."""
    found = []
    if any(not group.startswith("es.") for group in options):
        found.append("python")
    if any(group.startswith("es.") for group in options):
        found.append("javascript")
    return tuple(found)


def _dominant(weighted: Mapping[str, float]) -> tuple[str, float]:
    """The most counted option and its share of the weighted total."""
    items = sorted(weighted.items(), key=lambda kv: (-kv[1], kv[0]))
    total = sum(w for _, w in items)
    return (items[0][0], items[0][1] / total) if total else ("", 0.0)


def _rule_text(group: str, option: str) -> str:
    """The rule for a dominant option, or empty when there is none to write."""
    if group.startswith("libs."):
        return f"For {group.removeprefix('libs.')}, use {option}."
    if group.startswith("es.libs."):
        return f"{JS}, for {group.removeprefix('es.libs.')}, use {option}."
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
    if "prettier_width" in tooling:
        lines.append(
            f"Prettier formats JavaScript and TypeScript: keep lines to {tooling['prettier_width']} characters."
        )
    if "prettier_semi" in tooling:
        lines.append(
            "End statements with semicolons."
            if tooling["prettier_semi"] == "true"
            else "Write no semicolons (Prettier)."
        )
    if "prettier_quote" in tooling:
        lines.append(
            f"Use {tooling['prettier_quote']} quotes in JavaScript and TypeScript."
        )
    if "ts_strict" in tooling:
        lines.append("TypeScript runs in strict mode here: type everything.")
    if tooling.get("es_module") == "module":
        lines.append('This package is an ES module (`"type": "module"`): use `import`.')
    return tuple(lines)
