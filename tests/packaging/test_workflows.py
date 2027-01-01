"""The workflow files: the macOS runner comes from one variable and the build targets a fixed macOS."""

from __future__ import annotations

from pathlib import Path

import yaml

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


def _test_jobs() -> dict:
    text = (ROOT / ".github" / "workflows" / "tests.yml").read_text()
    return yaml.safe_load(text)["jobs"]


def test_a_docs_only_pull_request_skips_every_test_job_but_lint() -> None:
    jobs = _test_jobs()
    gate = "needs.changes.outputs.code == 'true'"
    gated = {name for name, job in jobs.items() if job.get("if") == gate}
    assert gated == set(jobs) - {"changes", "lint", "go-launcher"}
    assert all(jobs[name]["needs"] == "changes" for name in gated)


def test_the_go_launcher_job_runs_only_when_the_launcher_changes() -> None:
    jobs = _test_jobs()
    assert jobs["go-launcher"]["if"] == "needs.changes.outputs.go == 'true'"
    assert jobs["go-launcher"]["needs"] == "changes"
    assert "^(go/|" in jobs["changes"]["steps"][-1]["run"]


def test_the_job_the_ruleset_requires_keeps_its_name_when_it_is_skipped() -> None:
    assert _test_jobs()["other-os"]["name"] == "other-os (windows-2022)"


def test_the_macos_and_binary_builds_do_not_share_a_concurrency_group() -> None:
    groups = {}
    for name in ("macos", "build-binaries"):
        text = (ROOT / ".github" / "workflows" / f"{name}.yml").read_text()
        groups[name] = yaml.safe_load(text)["concurrency"]["group"]
    assert "github.workflow" not in "".join(groups.values())
    assert groups["macos"] != groups["build-binaries"]


def test_a_final_tag_also_tags_the_go_launcher_after_the_release_exists() -> None:
    text = (ROOT / ".github" / "workflows" / "release.yml").read_text()
    job = yaml.safe_load(text)["jobs"]["tag-go"]
    assert "needs.meta.outputs.is_rc == 'false'" in job["if"]
    assert job["needs"] == ["meta", "github-release"]
    assert job["permissions"] == {"contents": "write"}
    assert "TAG: go/v${{ needs.meta.outputs.version }}" in text


def test_the_go_tag_job_is_a_deployment_and_its_install_is_verified_after_it() -> None:
    release = yaml.safe_load(
        (ROOT / ".github" / "workflows" / "release.yml").read_text()
    )
    assert release["jobs"]["tag-go"]["environment"] == "go"
    assert "tag-go" in release["jobs"]["verify"]["needs"]
    verify = yaml.safe_load(
        (ROOT / ".github" / "workflows" / "verify-install.yml").read_text()
    )
    job = verify["jobs"]["go"]
    assert job["if"] == "needs.resolve.outputs.is_rc == 'false'"
    assert any("go install" in str(step.get("run", "")) for step in job["steps"])
