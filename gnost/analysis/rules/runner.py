"""Runs the rules of one analyzer over a list of files and returns findings.

`RuleRunner` picks each file's language and the rules that apply, asks the Rust core for the hits of all
files at once, and turns every hit into a `UnifiedFinding`. A file that cannot be read or parsed is
skipped and counted; one bad file never stops an analysis.
"""

from __future__ import annotations

import dataclasses
import os
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from gnost.analysis.core.models import SeverityLevel, UnifiedFinding
from gnost.analysis.languages import AnalysisLanguages
from gnost.analysis.rules.base import Rule, RuleHit, RuleSettings, is_test_path
from gnost.analysis.rules.registry import RuleRegistry, default_registry
from gnost.facts.native import load_core


@dataclass
class RuleRun:
    """What one analyzer's rules found over a set of files."""

    findings: List[UnifiedFinding] = field(default_factory=list)
    files_analyzed: int = 0
    skipped: List[str] = field(default_factory=list)  # "path: reason"


@dataclass(frozen=True)
class Job:
    """One file to check: where it is, how it is shown, its language and the rules that apply."""

    path: str
    display: str
    language: str
    rules: Tuple[Rule, ...]


class RuleRunner:
    """Applies the registry's rules, for one analyzer at a time."""

    def __init__(
        self,
        registry: Optional[RuleRegistry] = None,
        languages: Optional[AnalysisLanguages] = None,
        settings: Optional[RuleSettings] = None,
    ) -> None:
        self.registry = registry or default_registry()
        self.languages = languages or AnalysisLanguages()
        self.settings = settings or RuleSettings()

    def with_settings(self, settings: RuleSettings) -> "RuleRunner":
        """A runner with the same rules but other limits."""
        return RuleRunner(self.registry, self.languages, settings)

    def handles(self, path: str) -> bool:
        """True for files this runner analyzes (a supported language other than Python)."""
        language = self.languages.language_of(path)
        return language is not None and language != "python"

    def run(self, files: Sequence[str], analyzer: str, root: str) -> RuleRun:
        """Run `analyzer`'s rules on every file this runner handles."""
        result = RuleRun()
        jobs = [self._job(path, analyzer, root) for path in files if self.handles(path)]
        if not jobs:
            return result
        sent = [(j.path, [r.id for r in j.rules]) for j in jobs]
        limits = dataclasses.asdict(self.settings)
        for job, raw in zip(jobs, load_core().check_rules(sent, limits)):
            if raw.error is not None:
                result.skipped.append(f"{job.path}: {raw.error}")
                continue
            result.files_analyzed += 1
            result.findings.extend(self._findings(job, raw.hits))
        return result

    def _job(self, path: str, analyzer: str, root: str) -> Job:
        language = self.languages.language_of(path) or ""
        # real paths on both sides: a symlinked folder (macOS /tmp) must not give "../../.." names
        display = os.path.relpath(
            os.path.realpath(path), os.path.realpath(root)
        ).replace(os.sep, "/")
        quiet = is_test_path(display)
        rules = tuple(
            r
            for r in self.registry.rules_for(language, analyzer)
            if not (r.skip_tests and quiet)
        )
        return Job(path, display, language, rules)

    @staticmethod
    def _findings(
        job: Job, rows: Sequence[Tuple[str, int, str, Optional[str], Optional[str]]]
    ) -> List[UnifiedFinding]:
        """The findings of one file, rule by rule in the registry's order."""
        by_rule: Dict[str, List[RuleHit]] = defaultdict(list)
        for rule_id, line, message, function, severity in rows:
            level = SeverityLevel(severity) if severity else None
            by_rule[rule_id].append(RuleHit(line, message, function, level))
        return [
            rule.finding(hit, job.display, job.language)
            for rule in job.rules
            for hit in rule.collect(by_rule.get(rule.id, []))
        ]
