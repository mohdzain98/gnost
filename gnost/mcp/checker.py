"""Checks one file on request for the `gnost_check` tool, fast by default.

`FileChecker` runs GNOST's analyzers on a single file: the rule engine for JS, TS, Java and Go, and
ruff, bandit, radon for Python. mypy is the slow part, so it runs only when asked (`full`).
Results are cached by file content, so checking an unchanged file again is free.
"""

from __future__ import annotations

import asyncio
import hashlib
import time
from dataclasses import dataclass
from pathlib import Path

from gnost.analysis.analyzers import (
    MaintainabilityAnalyzer,
    ObservabilityAnalyzer,
    ReadabilityAnalyzer,
    RobustnessAnalyzer,
)
from gnost.analysis.core.engine import UnifiedAnalysisEngine
from gnost.analysis.core.interfaces import AnalyzerRegistry
from gnost.analysis.core.models import (
    AnalysisConfiguration,
    SeverityLevel,
    UnifiedFinding,
)
from gnost.analysis.languages import AnalysisLanguages
from gnost.analysis.rules import PolyglotAnalyzer
from gnost.mcp.project import ProjectError

CACHE_LIMIT = 256
CHECK_TIMEOUT_SECONDS = 60
FAST_CONFIG = {"robustness": {"enable_mypy": False}}
PROJECT_WIDE_RULES = frozenset(
    {"LOW_OBSERVABILITY_COVERAGE", "POOR_OBSERVABILITY", "FAIR_OBSERVABILITY"}
)  # measured over a whole folder; for one file they mislead
SEVERITY_ORDER = {level: rank for rank, level in enumerate(SeverityLevel)}


@dataclass(frozen=True)
class CheckFinding:
    """One finding, reduced to what an agent needs to fix it."""

    line: int | None
    severity: SeverityLevel
    rule: str
    title: str
    message: str
    fix: str


@dataclass(frozen=True)
class CheckResult:
    """The findings of one file, worst first, and how they were produced."""

    findings: tuple[CheckFinding, ...]
    full: bool
    seconds: float


class FileChecker:
    """Runs the analyzers on one file and remembers the result until the file changes."""

    def __init__(self, registry: AnalyzerRegistry | None = None) -> None:
        self._registry = registry or _build_registry()
        self._languages = AnalysisLanguages()
        self._cache: dict[tuple[str, str, bool], CheckResult] = {}

    def check(self, file: Path, full: bool = False) -> CheckResult:
        """Check an existing file; `full` adds the mypy type check (about 4x slower)."""
        if self._languages.language_of(str(file)) is None:
            supported = ", ".join(AnalysisLanguages.names())
            raise ProjectError(f"{file.name}: not a supported file ({supported})")
        digest = hashlib.sha256(file.read_bytes()).hexdigest()
        key = (str(file), digest, full)
        if key not in self._cache:
            if len(self._cache) >= CACHE_LIMIT:
                self._cache.clear()
            self._cache[key] = self._run(file, full)
        return self._cache[key]

    def _run(self, file: Path, full: bool) -> CheckResult:
        """Run the analyzers on one file; `full` keeps mypy on."""
        config = AnalysisConfiguration(
            target_path=str(file),
            files=[str(file)],
            severity_threshold=SeverityLevel.INFO,
            parallel_execution=True,
            timeout_seconds=CHECK_TIMEOUT_SECONDS,
            analyzer_configs={} if full else FAST_CONFIG,
        )
        start = time.perf_counter()
        report = asyncio.run(
            UnifiedAnalysisEngine(self._registry).analyze(config)  # fresh: no history
        )
        findings = sorted(
            (
                _summarize(f)
                for f in report.findings
                if f.rule_id not in PROJECT_WIDE_RULES
            ),
            key=lambda f: (SEVERITY_ORDER[f.severity], f.line or 0),
        )
        return CheckResult(tuple(findings), full, time.perf_counter() - start)


def _summarize(finding: UnifiedFinding) -> CheckFinding:
    """The agent-facing view of a finding."""
    return CheckFinding(
        line=finding.location.line_number or None,  # 0 means the whole file
        severity=finding.severity,
        rule=finding.rule_id or finding.title,
        title=finding.title,
        message=finding.description or "",
        fix=finding.remediation_guidance or "",
    )


def _build_registry() -> AnalyzerRegistry:
    """The four analyzers, each wrapped to also cover JS, TS, Java and Go."""
    registry = AnalyzerRegistry()
    for analyzer in (
        RobustnessAnalyzer(),
        MaintainabilityAnalyzer(),
        ObservabilityAnalyzer(),
        ReadabilityAnalyzer(),
    ):
        registry.register(PolyglotAnalyzer(analyzer))
    return registry
