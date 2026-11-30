"""Tests for the faster analyze steps: Radon in-process and Bandit in batches (0.8.2).

The Radon diagnostics must start no process and agree with the radon command; the Bandit
step must start one process per batch and return the same findings, in input order, even
when a file in the batch cannot be parsed or a batch gives no readable report.
"""

from __future__ import annotations

import asyncio
import json
import shutil
import subprocess
from pathlib import Path
from typing import List

import pytest

from gnost.analysis.analyzers.robustness_analyzer import (
    BANDIT_MAX_ARG_CHARS,
    RobustnessAnalyzer,
)
from gnost.analysis.utils.mi import MIDiagnose

COMPLEX = '''
def route(kind, value, flag, other):
    """Branchy on purpose."""
    if kind == "a":
        if value > 1 and flag:
            return 1
        elif value < 0 or other:
            return 2
    for i in range(value):
        if i % 2:
            continue
        while flag and i:
            i -= 1
    return 3
'''

SWALLOWED = (
    "def f():\n    try:\n        return 1 / 0\n    except Exception:\n        pass\n"
)
NO_TIMEOUT = "import requests\n\n\ndef get(url):\n    return requests.get(url)\n"


# ---- Radon in-process ----


def test_radon_diagnostics_start_no_process(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = tmp_path / "module.py"
    source.write_text(COMPLEX, encoding="utf-8")

    def refuse(*args: object, **kwargs: object) -> None:
        raise AssertionError("a subprocess was started")

    monkeypatch.setattr(subprocess, "run", refuse)
    monkeypatch.setattr(subprocess, "Popen", refuse)
    report = MIDiagnose.analyze_file(str(source))
    assert set(report) == {"stats", "comment_density", "suggestions", "hcf", "cc_avg"}
    assert "multi_line_commnets" in report["stats"]  # the existing key, unchanged
    assert report["cc_avg"] > 1


@pytest.mark.skipif(shutil.which("radon") is None, reason="needs the radon command")
def test_radon_in_process_matches_the_command(tmp_path: Path) -> None:
    source = tmp_path / "module.py"
    source.write_text(COMPLEX, encoding="utf-8")
    command = subprocess.run(
        ["radon", "mi", "--json", str(source)], capture_output=True, text=True
    )
    expected = json.loads(command.stdout)[str(source)]["mi"]
    stats = MIDiagnose.analyze_file(str(source))["stats"]
    assert stats["maintainability_index"] == pytest.approx(expected)


def test_radon_raises_on_a_file_it_cannot_parse(tmp_path: Path) -> None:
    broken = tmp_path / "broken.py"
    broken.write_text("def broken(:\n    pass\n", encoding="utf-8")
    with pytest.raises(SyntaxError):
        MIDiagnose.analyze_file(str(broken))


# ---- Bandit in batches ----


def test_batches_fit_on_one_command_line() -> None:
    files = [f"/repo/pkg/module_{i:04d}.py" for i in range(2000)]
    batches = RobustnessAnalyzer._batch_files(files)
    assert [f for batch in batches for f in batch] == files  # nothing lost or reordered
    assert len(batches) > 1
    for batch in batches:
        assert sum(len(f) + 3 for f in batch) <= BANDIT_MAX_ARG_CHARS
    huge = "/" + "x" * (BANDIT_MAX_ARG_CHARS + 10) + ".py"
    assert RobustnessAnalyzer._batch_files(["a.py", huge, "b.py"]) == [
        ["a.py"],
        [huge],
        ["b.py"],
    ]


def _project(root: Path) -> List[str]:
    """Three files: a bare except-pass, a broken file, and a request without timeout."""
    (root / "a_swallow.py").write_text(SWALLOWED, encoding="utf-8")
    (root / "b_broken.py").write_text("def broken(:\n", encoding="utf-8")
    (root / "c_request.py").write_text(NO_TIMEOUT, encoding="utf-8")
    return [str(root / n) for n in ("a_swallow.py", "b_broken.py", "c_request.py")]


@pytest.mark.skipif(shutil.which("bandit") is None, reason="needs bandit")
def test_one_bandit_process_finds_both_checks_in_input_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _project(tmp_path)
    analyzer = RobustnessAnalyzer()
    calls: List[List[str]] = []
    real = analyzer._bandit_output

    async def counted(batch: List[str]) -> str:
        calls.append(batch)
        return await real(batch)

    monkeypatch.setattr(analyzer, "_bandit_output", counted)
    findings = asyncio.run(analyzer._run_bandit_check(files))
    assert len(calls) == 1  # one process for the whole batch
    where = [Path(f.location.file_path).name for f in findings]
    assert where == ["a_swallow.py", "c_request.py"]  # the broken file hides nothing
    assert all(f.rule_id in ("B110", "B113") for f in findings)


@pytest.mark.skipif(shutil.which("bandit") is None, reason="needs bandit")
def test_an_unreadable_batch_is_retried_file_by_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = _project(tmp_path)
    analyzer = RobustnessAnalyzer()
    real = analyzer._bandit_output
    calls: List[int] = []

    async def flaky(batch: List[str]) -> str:
        calls.append(len(batch))
        return "not json" if len(batch) > 1 else await real(batch)

    monkeypatch.setattr(analyzer, "_bandit_output", flaky)
    findings = asyncio.run(analyzer._run_bandit_check(files))
    assert calls == [3, 1, 1, 1]
    assert [Path(f.location.file_path).name for f in findings] == [
        "a_swallow.py",
        "c_request.py",
    ]
