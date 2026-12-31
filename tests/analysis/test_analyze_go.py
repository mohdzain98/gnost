"""`gnost analyze` on Go: which files it takes, and the real command line."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Set

import pytest

import gnost.cli.app as app
from gnost.analysis.analyzers import RobustnessAnalyzer
from gnost.analysis.languages import AnalysisLanguages
from gnost.analysis.rules.analyzer import PolyglotAnalyzer
from gnost.ci.exit_codes import ExitCode
from gnost.cli.commands.analysis import Analysis

PROBLEM_GO = (
    "package store\n\n"
    'import (\n\t"fmt"\n\t"os/exec"\n)\n\n'
    "func Load(name string) {\n"
    '\terr := exec.Command("sh", "-c", name).Run()\n'
    "\tif err != nil {\n\t}\n"
    '\tfmt.Println("done")\n'
    "}\n"
)


def write(root: Path, *names: str) -> None:
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(PROBLEM_GO if name.endswith(".go") else "x = 1\n")


def collected(root: Path, *languages: str) -> Set[str]:
    files, _ = Analysis().collect_code_files(
        str(root), languages=AnalysisLanguages(languages or None)
    )
    return {Path(f).relative_to(root.resolve()).as_posix() for f in files}


def analyze(monkeypatch: pytest.MonkeyPatch, *flags: str) -> int:
    monkeypatch.setattr(
        "sys.argv", ["gnost", "analyze", ".", "--no-progress", "--quiet", *flags]
    )
    return int(app.main())


def findings(project: Path) -> List[dict]:
    report = project / ".gnost" / "analysis" / "analysis.json"
    return json.loads(report.read_text(encoding="utf-8"))["findings"]


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    (tmp_path / ".git").mkdir()
    write(tmp_path, "store/load.go", "tool.py")
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.mark.parametrize("folder", ["build", "out", "dist", "target", "env"])
def test_a_go_package_may_have_the_name_of_an_output_folder(
    tmp_path: Path, folder: str
) -> None:
    write(tmp_path, "main.go", f"cmd/{folder}/sub/a.go", f"{folder}/b.go")
    write(tmp_path, f"{folder}/c.js", f"{folder}/D.java")
    assert collected(tmp_path) == {
        "main.go",
        f"cmd/{folder}/sub/a.go",
        f"{folder}/b.go",
    }


def test_only_go_files_are_taken_from_an_env_folder(tmp_path: Path) -> None:
    write(tmp_path, "main.go", "env/a.go", "env/a.py", "env/node_modules/x/b.go")
    assert collected(tmp_path) == {"main.go", "env/a.go"}
    assert collected(tmp_path, "python") == set()


def test_a_virtual_environment_called_env_stays_out(tmp_path: Path) -> None:
    write(tmp_path, "main.go", "env/pyvenv.cfg", "env/lib/a.go")
    assert collected(tmp_path) == {"main.go"}


def test_a_project_with_code_only_in_env_and_one_other_folder(tmp_path: Path) -> None:
    write(tmp_path, "env/a.go", "store/b.go")
    assert collected(tmp_path) == {"env/a.go", "store/b.go"}


def test_go_files_in_an_ignored_output_folder_are_output(tmp_path: Path) -> None:
    write(tmp_path, "main.go", "build/a.go", "cmd/build/b.go", "dist/c.go")
    (tmp_path / ".gitignore").write_text("/build/\n")
    assert collected(tmp_path) == {"main.go", "cmd/build/b.go", "dist/c.go"}


def test_vendor_testdata_and_hidden_folders_stay_out(tmp_path: Path) -> None:
    write(
        tmp_path, "main.go", "main_test.go", "vendor/x.org/a/a.go", "vendor/dist/a.go"
    )
    write(tmp_path, "api/testdata/a.go", ".cache/a.go", "node_modules/a/a.go")
    assert collected(tmp_path) == {"main.go", "main_test.go"}


def test_the_analyzer_without_a_file_list_leaves_vendor_out(tmp_path: Path) -> None:
    write(tmp_path, "main.go", "vendor/x.org/a/a.go", "testdata/a.go", "env/a.go")
    found = PolyglotAnalyzer(RobustnessAnalyzer())._discover(str(tmp_path))
    assert [Path(f).relative_to(tmp_path).as_posix() for f in found] == [
        "env/a.go",
        "main.go",
    ]


def test_the_language_option_selects_go(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert analyze(monkeypatch, "-o", "--language", "go") == ExitCode.OK
    found = findings(project)
    assert {f["location"]["file_path"] for f in found} == {"store/load.go"}
    assert {(f["rule_id"], f["source_analyzer"]) for f in found} == {
        ("ROB-UNSAFE-EXEC", "robustness"),
        ("ROB-EMPTY-CATCH", "robustness"),
        ("OBS-PRINT-LOGGING", "observability"),
    }


def test_go_is_analyzed_by_default_next_to_python(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert analyze(monkeypatch, "-o", "-a", "observability") == ExitCode.OK
    assert "store/load.go" in {f["location"]["file_path"] for f in findings(project)}


def test_a_limit_applies_to_go(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    flags = ("-o", "--language", "go", "--limit", "max_function_lines=3")
    assert analyze(monkeypatch, *flags) == ExitCode.OK
    assert "MNT-LONG-FUNCTION" in {f["rule_id"] for f in findings(project)}
