"""The skills benchmark harness: tasks, workspaces, the claude call and scoring, with a fake claude.

Nothing here calls a model. The subject app's own tests run too, so the benchmark stays valid.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

from benchmarks import run as bench

GNOST = shutil.which("gnost") or str(Path(sys.executable).parent / "gnost")

FAKE_CLAUDE = """#!{python}
import json, os, pathlib, sys
prompt = sys.stdin.read()
open(os.environ["FAKE_LOG"], "w").write(json.dumps({{"argv": sys.argv[1:], "prompt": prompt, "cwd": os.getcwd()}}))
pathlib.Path("shop/extra.py").write_text('def shout(text):\\n    print(text)\\n')
print(json.dumps({{"type": "assistant", "message": {{"content": [{{"type": "tool_use", "name": "mcp__gnost__gnost_check"}}]}}}}))
print(json.dumps({{"type": "result", "total_cost_usd": 0.12, "num_turns": 3, "is_error": False}}))
"""

pytestmark = pytest.mark.skipif(
    sys.platform == "win32", reason="the fake claude is a shell script"
)


class TestTasks:
    def test_the_task_file_loads_with_unique_ids(self) -> None:
        tasks = bench.load_tasks()
        assert len(tasks) == 6
        assert len({t.id for t in tasks}) == 6

    def test_a_prompt_never_mentions_gnost_or_quality(self) -> None:
        for task in bench.load_tasks():
            lowered = task.prompt.lower()
            assert not any(
                word in lowered for word in ("gnost", "skill", "quality", "lint")
            )

    def test_an_unknown_task_is_refused(self) -> None:
        with pytest.raises(SystemExit):
            bench.load_tasks(["nope"])

    def test_the_subject_app_passes_its_own_tests(self, tmp_path: Path) -> None:
        copy = tmp_path / "shop"
        shutil.copytree(bench.SUBJECT, copy, ignore=bench.IGNORED)
        done = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=copy,
            capture_output=True,
            text=True,
        )
        assert done.returncode == 0, done.stdout


class TestWorkspace:
    def test_the_control_gets_no_gnost_files_and_no_claude_md(
        self, tmp_path: Path
    ) -> None:
        root = bench.Workspace(tmp_path / "w", bench.Arm.CONTROL, GNOST).create()
        assert not (root / ".claude" / "skills").exists()
        assert not (root / ".gnost").exists()
        assert (
            json.loads((root / ".claude/settings.json").read_text()) == bench.SETTINGS
        )
        assert (root / ".git").is_dir() and (root / "shop" / "checkout.py").is_file()

    def test_the_gnost_arm_gets_the_skills_and_the_check_tool(
        self, tmp_path: Path
    ) -> None:
        workspace = bench.Workspace(tmp_path / "w", bench.Arm.GNOST, GNOST)
        root = workspace.create()
        assert (root / ".claude/skills/gnost-quality/SKILL.md").is_file()
        servers = json.loads(workspace.mcp_config().read_text())["mcpServers"]
        assert servers["gnost"]["args"] == ["mcp", str(root)]

    def test_the_control_has_an_empty_mcp_config(self, tmp_path: Path) -> None:
        workspace = bench.Workspace(tmp_path / "w", bench.Arm.CONTROL, GNOST)
        workspace.create()
        assert json.loads(workspace.mcp_config().read_text()) == {"mcpServers": {}}


class TestSession:
    def command(self, arm: bench.Arm, tmp_path: Path) -> list[str]:
        workspace = bench.Workspace(tmp_path / "w", arm, GNOST)
        workspace.create()
        return bench.Session("claude", workspace).command()

    def test_both_arms_are_capped_isolated_and_may_only_edit_the_copy(
        self, tmp_path: Path
    ) -> None:
        for arm in bench.Arm:
            command = self.command(arm, tmp_path)
            assert command[command.index("--max-budget-usd") + 1] == "1.0"
            assert (
                "--strict-mcp-config" in command
                and "--no-session-persistence" in command
            )
            assert command[command.index("--setting-sources") + 1] == "project"
            assert "--dangerously-skip-permissions" not in command

    def test_only_the_gnost_arm_may_call_the_check_tool(self, tmp_path: Path) -> None:
        assert "mcp__gnost__gnost_check" in self.command(bench.Arm.GNOST, tmp_path)
        assert "mcp__gnost__gnost_check" not in self.command(
            bench.Arm.CONTROL, tmp_path
        )

    def test_the_stream_gives_cost_turns_and_check_calls(self) -> None:
        stream = "\n".join(
            [
                "not json",
                json.dumps(
                    {
                        "type": "assistant",
                        "message": {
                            "content": [{"name": "mcp__gnost__gnost_check"}] * 2
                        },
                    }
                ),
                json.dumps(
                    {
                        "type": "result",
                        "total_cost_usd": 0.5,
                        "num_turns": 7,
                        "is_error": False,
                    }
                ),
            ]
        )
        result = bench.RunResult("t", "gnost", 1)
        bench.Session._read_stream(stream, result)
        assert (result.cost_usd, result.turns, result.check_calls) == (0.5, 7, 2)

    def test_events_of_other_shapes_are_skipped(self) -> None:
        stream = "\n".join(
            [
                json.dumps({"type": "system", "message": "text, not an object"}),
                json.dumps(["not", "an", "object"]),
                json.dumps({"type": "assistant", "message": {"content": "text"}}),
                json.dumps({"type": "result", "total_cost_usd": 0.1, "num_turns": 1}),
            ]
        )
        result = bench.RunResult("t", "control", 1)
        bench.Session._read_stream(stream, result)
        assert (result.cost_usd, result.turns, result.check_calls) == (0.1, 1, 0)

    def test_an_error_result_is_recorded(self) -> None:
        result = bench.RunResult("t", "control", 1)
        bench.Session._read_stream(
            json.dumps({"type": "result", "is_error": True, "result": "budget"}), result
        )
        assert result.error == "budget"


class TestScorer:
    def test_a_project_wide_finding_is_the_same_whatever_the_folder_is_called(
        self, tmp_path: Path
    ) -> None:
        finding = {"location": {"file_path": "my-folder"}}
        assert bench._file_of(finding, tmp_path / "my-folder") == "."
        assert bench._file_of({"location": {"file_path": "a.py"}}, tmp_path) == "a.py"

    def test_new_findings_are_what_the_run_added(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        scorer = bench.Scorer(GNOST)
        before = Counter({("D103", "a.py"): 1})
        after = Counter({("D103", "a.py"): 1, ("D103", "b.py"): 2, ("E501", "a.py"): 1})
        monkeypatch.setattr(scorer, "baseline", lambda scratch: before)
        monkeypatch.setattr(scorer, "analyze", lambda root: (7.5, after))
        monkeypatch.setattr(scorer, "tests_pass", staticmethod(lambda root: True))
        result = bench.RunResult("t", "control", 1)
        scorer.score(tmp_path, tmp_path, result)
        assert result.new_findings == {"D103 b.py": 2, "E501 a.py": 1}
        assert (result.score, result.findings, result.tests_passed) == (7.5, 4, True)


class TestBenchmark:
    def test_a_full_run_with_a_fake_claude_scores_both_arms(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        fake = tmp_path / "claude"
        fake.write_text(FAKE_CLAUDE.format(python=sys.executable), encoding="utf-8")
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        monkeypatch.setenv("FAKE_LOG", str(tmp_path / "call.json"))
        monkeypatch.setenv("GNOST_NO_UPDATE_CHECK", "1")
        results = bench.Benchmark(str(fake), GNOST, tmp_path / "out").run(
            bench.load_tasks(["notify-retry"]), repeats=1
        )
        assert [r.arm for r in results] == ["control", "gnost"]
        assert all(
            r.tests_passed and r.cost_usd == 0.12 and r.turns == 3 for r in results
        )
        assert [r.check_calls for r in results] == [1, 1]
        assert all(r.score is not None and not r.error for r in results)
        assert (
            sum(results[0].new_findings.values()) > 0
        )  # the fake adds a file with no docstring
        logged = json.loads((tmp_path / "call.json").read_text())
        assert "GNOST" not in logged["prompt"] and Path(logged["cwd"]).name.startswith(
            "notify-retry"
        )
        report = (tmp_path / "out" / "results.md").read_text()
        assert "| notify-retry | control | 1 | pass |" in report
        assert os.path.exists(tmp_path / "out" / "results.json")

    def test_a_finished_run_is_kept_and_a_failed_one_is_redone(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        out = tmp_path / "out"
        out.mkdir()
        good = bench.RunResult("notify-retry", "control", 1, tests_passed=True)
        bad = bench.RunResult("notify-retry", "gnost", 1, error="API Error")
        bench.write_report([good, bad], out)
        redone: list[str] = []
        monkeypatch.setattr(
            bench.Benchmark,
            "_one",
            lambda self, task, arm, repeat: (
                redone.append(arm.value)
                or bench.RunResult(task.id, arm.value, repeat, tests_passed=True)
            ),
        )
        results = bench.Benchmark("claude", GNOST, out).run(
            bench.load_tasks(["notify-retry"]), repeats=1
        )
        assert redone == ["gnost"] and results[0] == good
        assert [r.error for r in results] == ["", ""]
