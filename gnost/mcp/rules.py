"""What `gnost_rules` tells an agent: the checks GNOST applies to each language.

JS, TS, Java and Go rules come from the rule registry (id, severity, fix); Python is checked by
external tools, so its entry comes from the analyzer guides the HTML report also shows.
"""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path

import gnost.reporters
from gnost.analysis.languages import AnalysisLanguages
from gnost.analysis.rules import Rule, RuleRegistry, RuleSettings
from gnost.mcp.project import ProjectError

GUIDES = Path(gnost.reporters.__file__).parent / "templates" / "analyzer_guides.json"


def describe_rules(
    registry: RuleRegistry, language: str | None = None, analyzer: str | None = None
) -> str:
    """The rules of one language (or all) as text; `analyzer` narrows it to one analyzer."""
    names = AnalysisLanguages.names()
    if language is not None and language.lower() not in names:
        raise ProjectError(
            f"Unknown language {language!r}; choose from {', '.join(names)}"
        )
    chosen = [language.lower()] if language else names
    sections = [
        _python_section(analyzer)
        if name == "python"
        else _rules_section(registry, name, analyzer)
        for name in chosen
    ]
    return "\n\n".join(section for section in sections if section) or "No rules match."


def _python_section(analyzer: str | None) -> str:
    """Python's analyzers from the guides (empty when `analyzer` matches none)."""
    guides = json.loads(GUIDES.read_text(encoding="utf-8"))["analyzers"]
    lines = ["python: checked by external tools; rule ids are the tools' own codes"]
    for name, guide in guides.items():
        if analyzer and analyzer != name:
            continue
        lines.append(
            f"{name} ({', '.join(guide['tools_used'])}): {guide['description']}"
        )
        lines.extend(f"  - {item}" for item in guide["what_it_finds"])
        lines.extend(
            f"  {row['severity']}: {row['description']}"
            for row in guide["severity_focus"]
        )
    return "\n".join(lines) if len(lines) > 1 else ""


def _rules_section(registry: RuleRegistry, language: str, analyzer: str | None) -> str:
    """One language's rules with the limits, or empty when it has none."""
    rules = registry.rules_for(language, analyzer)
    if not rules:
        return ""
    limits = ", ".join(
        f"{k}={v}" for k, v in dataclasses.asdict(RuleSettings()).items()
    )
    lines = [f"{language}: {len(rules)} rules; limits: {limits}"]
    lines.extend(
        _rule_line(rule) for rule in sorted(rules, key=lambda r: (r.analyzer, r.id))
    )
    return "\n".join(lines)


def _rule_line(rule: Rule) -> str:
    """One rule as a line: id, severity, analyzer, title and fix."""
    return f"  {rule.id} [{rule.severity.value}, {rule.analyzer}] {rule.title}. Fix: {rule.remediation}"
