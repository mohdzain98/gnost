from pathlib import Path

import pytest

import gnost.cli.app as app
from gnost.analysis.core.models import (
    ConsolidatedReport,
    AnalysisMetrics,
    SeverityLevel,
    UnifiedFinding,
)


def test_analysis_output_paths_are_under_the_gnost_folder(tmp_path: Path):
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    (repo_root / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")

    target = repo_root / "src" / "module.py"
    target.parent.mkdir()
    target.write_text("x = 1\n", encoding="utf-8")

    assert app._analysis_output_path(str(target)) == str(
        repo_root / ".gnost" / "analysis" / "analysis.json"
    )
    assert app._analysis_html_output_path(str(target)) == str(
        repo_root / ".gnost" / "analysis" / "analysis.html"
    )


def test_analysis_output_stays_in_the_project_without_a_repo_marker(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No .git or pyproject.toml anywhere above: never write to the filesystem root."""
    project = tmp_path / "app"
    project.mkdir()
    real_isdir, real_isfile = app.os.path.isdir, app.os.path.isfile
    marker = ("/.git", "/pyproject.toml")
    monkeypatch.setattr(
        app.os.path,
        "isdir",
        lambda p: False if str(p).endswith(marker) else real_isdir(p),
    )
    monkeypatch.setattr(
        app.os.path,
        "isfile",
        lambda p: False if str(p).endswith(marker) else real_isfile(p),
    )
    assert app._analysis_output_path(str(project)) == str(
        project / ".gnost" / "analysis" / "analysis.json"
    )


def test_analyze_list_analyzers(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)

    class DummyRegistry:
        def list_analyzer_names(self):
            return ["robustness", "readability"]

    monkeypatch.setattr(app.analysis, "initialize_analyzers", lambda: None)
    monkeypatch.setattr(app.analysis, "get_analyzer_registry", lambda: DummyRegistry())
    monkeypatch.setattr("sys.argv", ["gnost", "analyze", "--list-analyzers"])

    result = app.main()
    captured = capsys.readouterr()
    assert result == 0
    assert "robustness" in captured.out
    assert "readability" in captured.out


def test_analyze_with_no_python_files_returns_zero(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(app.analysis, "initialize_analyzers", lambda: None)

    def empty_collect(_target_path: str, *, exts=None):
        return [], 0

    monkeypatch.setattr(app.analysis, "collect_code_files", empty_collect)
    monkeypatch.setattr("sys.argv", ["gnost", "analyze", "."])

    result = app.main()
    assert result == 0


def test_analyze_out_writes_json_and_html_files(monkeypatch, tmp_path):
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    (repo_root / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    (repo_root / "sample.py").write_text("x = 1\n", encoding="utf-8")
    monkeypatch.chdir(repo_root)

    captured = {}

    monkeypatch.setattr(app.analysis, "initialize_analyzers", lambda: None)

    def collect(_, *, exts=None):
        return [str(repo_root / "sample.py")], 1

    monkeypatch.setattr(app.analysis, "collect_code_files", collect)

    async def fake_run_async(cfg, show_progress: bool):
        metrics = AnalysisMetrics(
            analyzer_name="robustness",
            execution_time_seconds=0.01,
            files_analyzed=1,
            findings_count=0,
        )
        report = ConsolidatedReport(
            target_path=str(repo_root),
            findings=[
                UnifiedFinding(
                    title="test",
                    description="test finding",
                    severity=SeverityLevel.HIGH,
                    source_analyzer="robustness",
                )
            ],
            analysis_metrics=[metrics],
            summary={"risk_score": 30.0},
        )
        return report

    monkeypatch.setattr(app.analysis, "run_async", fake_run_async)

    def fake_write_json_file(path: str, data: dict, compact: bool):
        captured["json"] = path
        captured["compact"] = compact
        captured["payload"] = data

    def fake_render_html(payload: dict, output_path: str):
        captured["html"] = output_path
        captured["render_payload"] = payload

    monkeypatch.setattr(app.analysis, "write_json_file", fake_write_json_file)
    monkeypatch.setattr(app, "render_analysis_html", fake_render_html)

    monkeypatch.setattr("sys.argv", ["gnost", "analyze", ".", "-o", "--compact"])

    result = app.main()
    assert result == 0
    assert captured["json"] == str(repo_root / ".gnost" / "analysis" / "analysis.json")
    assert captured["html"] == str(repo_root / ".gnost" / "analysis" / "analysis.html")
    assert captured["compact"] is True
    assert "findings" in captured["payload"]


def test_collect_code_files_keeps_the_source_when_tests_outnumber_it(tmp_path: Path):
    for name in ("a", "b", "c"):
        (tmp_path / "tests").mkdir(exist_ok=True)
        (tmp_path / "tests" / f"test_{name}.py").write_text("x = 1\n")
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "core.py").write_text("x = 1\n")

    files, _ = app.analysis.collect_code_files(str(tmp_path))

    assert any(f.endswith("core.py") for f in files)
    assert len(files) == 4


def test_collect_code_files_steps_into_a_single_wrapper_folder(tmp_path: Path):
    inner = tmp_path / "project-main" / "src"
    inner.mkdir(parents=True)
    (inner / "app.py").write_text("x = 1\n")

    files, _ = app.analysis.collect_code_files(str(tmp_path))

    assert [Path(f).name for f in files] == ["app.py"]


def test_one_file_can_be_collected(tmp_path: Path) -> None:
    code, text = tmp_path / "app.py", tmp_path / "notes.txt"
    code.write_text("x = 1\n", encoding="utf-8")
    text.write_text("hello\n", encoding="utf-8")
    assert app.analysis.collect_code_files(str(code)) == ([str(code)], 1)
    assert app.analysis.collect_code_files(str(text)) == ([], 0)


def test_analyze_accepts_a_single_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setenv("GNOST_NO_UPDATE_CHECK", "1")
    target = tmp_path / "app.py"
    target.write_text("def f(x):\n    return x + 1\n", encoding="utf-8")
    argv = ["gnost", "analyze", str(target), "-a", "readability", "--no-progress"]
    monkeypatch.setattr("sys.argv", argv)
    assert app.main() == 0
    assert "final score" in capsys.readouterr().out
