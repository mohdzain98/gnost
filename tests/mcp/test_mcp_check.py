"""`gnost_check` and `gnost_rules`: findings for one file, the rule catalog, the path rules."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from gnost.analysis.core.models import SeverityLevel
from gnost.analysis.rules import default_registry
from gnost.mcp.checker import FileChecker
from gnost.mcp.project import ProjectData, ProjectError
from gnost.mcp.rules import describe_rules
from gnost.mcp.tools import CheckTool, RulesTool

UNTYPED = "def f(x):\n    return x\n"
TYPE_ERROR = 'count: int = "three"\n'
EMPTY_GO_CHECK = "package a\n\nfunc run() {\n\tif err := work(); err != nil {\n\t}\n}\n"
EMPTY_CATCH = "function run() {\n  try {\n    go();\n  } catch (e) {}\n}\n"


@pytest.fixture(scope="module")
def checker() -> FileChecker:
    return FileChecker()


def write(root: Path, name: str, text: str) -> Path:
    path = root / name
    path.write_text(text, encoding="utf-8")
    return path


class TestFileChecker:
    def test_quick_check_of_a_python_file(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        result = checker.check(write(tmp_path, "a.py", UNTYPED))
        rules = {f.rule for f in result.findings}
        assert "D103" in rules  # missing docstring, from ruff
        assert not result.full

    def test_folder_wide_findings_are_not_reported_for_one_file(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        # one file without logging: the folder-wide coverage rules would fire on it
        findings = checker.check(write(tmp_path, "a.py", UNTYPED)).findings
        rules = {f.rule for f in findings}
        assert not rules & {"LOW_OBSERVABILITY_COVERAGE", "POOR_OBSERVABILITY"}
        assert "D103" in rules  # the real findings stay

    def test_the_rule_engine_checks_javascript(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        result = checker.check(write(tmp_path, "a.js", EMPTY_CATCH))
        hit = next(f for f in result.findings if f.rule == "ROB-EMPTY-CATCH")
        assert hit.line == 4 and hit.fix

    def test_the_rule_engine_checks_go(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        result = checker.check(write(tmp_path, "a.go", EMPTY_GO_CHECK))
        (hit,) = result.findings
        assert (hit.rule, hit.line) == ("ROB-EMPTY-CATCH", 4) and hit.fix

    def test_types_are_checked_only_when_asked(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        path = write(tmp_path, "t.py", TYPE_ERROR)
        quick = {f.rule for f in checker.check(path).findings}
        full = {f.rule for f in checker.check(path, full=True).findings}
        assert "assignment" not in quick and "assignment" in full

    def test_findings_come_worst_first(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        findings = checker.check(write(tmp_path, "a.py", UNTYPED)).findings
        order = list(SeverityLevel)
        ranks = [order.index(f.severity) for f in findings]
        assert ranks == sorted(ranks)

    def test_an_unchanged_file_is_not_checked_again(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        checker, runs = FileChecker(), []
        original = checker._run
        monkeypatch.setattr(
            checker,
            "_run",
            lambda *a: runs.append(a) or original(*a),  # type: ignore[func-returns-value]
        )
        path = write(tmp_path, "a.py", UNTYPED)
        first = checker.check(path)
        assert checker.check(path) is first and len(runs) == 1
        path.write_text(UNTYPED + "\n\ndef g():\n    pass\n", encoding="utf-8")
        checker.check(path)
        assert len(runs) == 2

    def test_other_files_are_refused(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        with pytest.raises(ProjectError, match="not a supported file"):
            checker.check(write(tmp_path, "notes.txt", "hello"))


class TestCheckTool:
    def tool(self, checker: FileChecker) -> CheckTool:
        return CheckTool(checker)

    def test_lists_findings_with_the_fix(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        write(tmp_path, "a.js", EMPTY_CATCH)
        text = self.tool(checker).run(ProjectData(str(tmp_path)), {"file": "a.js"})
        assert "a.js:" in text and "line 4" in text and "ROB-EMPTY-CATCH" in text
        assert "Fix:" in text and "mypy skipped" in text

    def test_works_without_a_previous_onboard(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        write(tmp_path, "a.py", UNTYPED)
        assert not (tmp_path / ".gnost").exists()
        self.tool(checker).run(ProjectData(str(tmp_path)), {"file": "a.py"})

    def test_a_path_outside_the_project_is_refused(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        project = tmp_path / "project"
        project.mkdir()
        write(tmp_path, "secret.py", UNTYPED)
        (project / "link.py").symlink_to(tmp_path / "secret.py")
        for name in ("../secret.py", str(tmp_path / "secret.py"), "link.py"):
            with pytest.raises(ProjectError, match="outside the project"):
                self.tool(checker).run(ProjectData(str(project)), {"file": name})

    def test_a_folder_or_missing_file_is_refused(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        (tmp_path / "pkg").mkdir()
        for name in ("pkg", "missing.py"):
            with pytest.raises(ProjectError, match="not a file"):
                self.tool(checker).run(ProjectData(str(tmp_path)), {"file": name})

    def test_arguments_are_validated(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        write(tmp_path, "a.py", UNTYPED)
        project = ProjectData(str(tmp_path))
        with pytest.raises(ProjectError, match="true or false"):
            self.tool(checker).run(project, {"file": "a.py", "full": "yes"})
        with pytest.raises(ProjectError, match="whole number"):
            self.tool(checker).run(project, {"file": "a.py", "limit": "3"})

    def test_limit_cuts_the_list_and_says_so(
        self, tmp_path: Path, checker: FileChecker
    ) -> None:
        write(tmp_path, "a.py", UNTYPED)
        text = self.tool(checker).run(
            ProjectData(str(tmp_path)), {"file": "a.py", "limit": 1}
        )
        assert "more; raise `limit`" in text and text.count("[") == 1


class TestRulesTool:
    def test_lists_the_rules_of_a_language(self, tmp_path: Path) -> None:
        text = RulesTool().run(
            ProjectData(str(tmp_path)), {"language": "java", "analyzer": "robustness"}
        )
        assert "ROB-EMPTY-CATCH [medium, robustness]" in text and "Fix:" in text
        assert "max_function_lines=60" in text

    def test_lists_the_go_rules(self, tmp_path: Path) -> None:
        text = RulesTool().run(ProjectData(str(tmp_path)), {"language": "go"})
        assert text.startswith("go: 15 rules") and "ROB-DEFER-IN-LOOP [low" in text

    def test_answers_without_a_previous_onboard(self, tmp_path: Path) -> None:
        assert "python:" in RulesTool().run(ProjectData(str(tmp_path)), {})

    def test_bad_arguments_are_refused(self, tmp_path: Path) -> None:
        with pytest.raises(ProjectError, match="must be text"):
            RulesTool().run(ProjectData(str(tmp_path)), {"language": 3})


def test_every_registered_rule_is_described() -> None:
    registry = default_registry()
    text = describe_rules(registry)
    for ids in registry.ids_by_language().values():
        assert all(rule_id in text for rule_id in ids)


def test_python_is_described_from_the_analyzer_guides() -> None:
    text = describe_rules(default_registry(), "Python", "robustness")
    assert "bandit, mypy" in text and "readability" not in text


def test_an_unknown_language_lists_the_choices() -> None:
    with pytest.raises(ProjectError, match="choose from python, javascript"):
        describe_rules(default_registry(), "cobol")


def test_check_over_stdio_keeps_stdout_clean_and_writes_nothing(
    tmp_path: Path,
) -> None:
    write(tmp_path, "a.py", UNTYPED)
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "gnost_check", "arguments": {"file": "a.py", "full": True}},
    }
    proc = subprocess.run(
        [sys.executable, "-m", "gnost.cli.app", "mcp", str(tmp_path)],
        input=json.dumps(request) + "\n",
        capture_output=True,
        text=True,
        timeout=120,
    )
    reply = json.loads(proc.stdout)  # one protocol line, nothing else on stdout
    assert reply["result"]["isError"] is False
    assert [p.name for p in tmp_path.iterdir()] == ["a.py"]
