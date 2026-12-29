"""The rule engine for languages that are not checked by external tools.

A `Rule` is a definition; the Rust core finds its hits. `RuleRegistry` keeps the rules of each language;
`RuleRunner` asks the core and turns hits into the same `UnifiedFinding`s the rest of `analyze` uses, so
scores, SARIF and baselines work for every language without changes.
"""

from gnost.analysis.rules.analyzer import PolyglotAnalyzer
from gnost.analysis.rules.base import Rule, RuleHit, RuleSettings
from gnost.analysis.rules.registry import RuleRegistry, default_registry
from gnost.analysis.rules.runner import RuleRunner

__all__ = [
    "PolyglotAnalyzer",
    "Rule",
    "RuleHit",
    "RuleRegistry",
    "RuleRunner",
    "RuleSettings",
    "default_registry",
]
