"""The workflow files: the macOS runner comes from one variable and the build targets a fixed macOS."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
RUNNER = "vars.MACOS_RUNNER || 'macos-15'"


def test_no_workflow_uses_the_moving_macos_latest_label() -> None:
    assert WORKFLOWS
    assert [w.name for w in WORKFLOWS if "macos-latest" in w.read_text()] == []


def test_the_macos_runner_label_is_written_only_as_the_variable_default() -> None:
    for workflow in WORKFLOWS:
        for number, line in enumerate(workflow.read_text().splitlines(), 1):
            code = line.split("#", 1)[0]
            if "macos-1" in code or "macos-2" in code:
                assert RUNNER in code, (
                    f"{workflow.name}:{number} names a macOS runner directly"
                )


def test_the_macos_workflow_sets_the_deployment_target_once() -> None:
    text = (ROOT / ".github" / "workflows" / "macos.yml").read_text()
    assert text.count("MACOSX_DEPLOYMENT_TARGET") == 1
    assert 'MACOSX_DEPLOYMENT_TARGET: "11.0"' in text
    assert "check/macos_minos.py 11.0" in text


def test_every_release_gate_stops_when_a_needed_job_was_cancelled() -> None:
    text = (ROOT / ".github" / "workflows" / "release.yml").read_text()
    gates = [
        line
        for line in text.splitlines()
        if line.strip().startswith("if:") and "!failure()" in line
    ]
    assert gates
    assert [g for g in gates if "!contains(needs.*.result, 'cancelled')" not in g] == []
