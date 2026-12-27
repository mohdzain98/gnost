"""`gnost.agents` and `gnost agent`: adapters, the runner and the saved consent.

Every adapter is exercised against a fake CLI (a script on PATH), never a real model.
"""

from __future__ import annotations

import json
import os
import stat
import sys
from pathlib import Path

import pytest

from gnost.agents import (
    ADAPTERS,
    AgentError,
    AgentRunner,
    AgentSettings,
    ClaudeAdapter,
    CodexAdapter,
    GeminiAdapter,
    get_adapter,
)
from gnost.cli.commands import agent as agent_command

pytestmark = pytest.mark.skipif(
    sys.platform == "win32", reason="the fake CLIs are shell-script shims"
)

FAKE = """#!{python}
import json, os, sys
mode = os.environ.get("FAKE_MODE", "ok")
if "--version" in sys.argv:
    if mode == "broken":
        sys.stderr.write("cannot start\\n"); sys.exit(1)
    print("fake 1.2.3"); sys.exit(0)
prompt = sys.stdin.read()
if mode == "fail":
    sys.stderr.write("boom\\n"); sys.exit(3)
if mode == "slow":
    import time; time.sleep(5)
log = os.environ.get("FAKE_LOG")
if log:
    json.dump({{"args": sys.argv[1:], "prompt": prompt, "cwd": os.getcwd(),
               "entries": os.listdir(".")}}, open(log, "w"))
answer = "the answer"
name = os.path.basename(sys.argv[0])
if name == "claude":
    print(json.dumps({{"result": answer}}))
elif name == "gemini":
    print(json.dumps({{"response": answer}}))
else:
    print(answer)
"""


@pytest.fixture
def fakes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Fake claude, codex and gemini first on PATH, and an isolated GNOST home."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name in ADAPTERS:
        script = bin_dir / name
        script.write_text(FAKE.format(python=sys.executable), encoding="utf-8")
        script.chmod(script.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("GNOST_HOME", str(tmp_path / "home"))
    monkeypatch.delenv("FAKE_MODE", raising=False)
    return bin_dir


class TestAdapterCommands:
    """The flags are pinned: a CLI release that renames one must be noticed here."""

    def test_claude_runs_headless_with_every_tool_off(self) -> None:
        assert ClaudeAdapter().command() == [
            "claude", "-p", "--output-format", "json", "--tools", "", "--no-session-persistence",
        ]  # fmt: skip

    def test_codex_runs_in_a_read_only_sandbox(self) -> None:
        assert CodexAdapter().command() == [
            "codex", "exec", "--sandbox", "read-only", "--skip-git-repo-check", "-",
        ]  # fmt: skip

    def test_gemini_runs_in_plan_mode(self) -> None:
        command = GeminiAdapter().command()
        assert command[:5] == ["gemini", "--approval-mode", "plan", "-o", "json"]
        assert "--yolo" not in command and "-y" not in command

    def test_no_adapter_asks_for_write_access(self) -> None:
        for cls in ADAPTERS.values():
            joined = " ".join(cls().command())
            assert "dangerously" not in joined and "full-access" not in joined


class TestParse:
    def test_claude_reads_the_result_field(self) -> None:
        assert ClaudeAdapter().parse(json.dumps({"result": " hi "})) == "hi"

    def test_gemini_reads_the_response_field(self) -> None:
        assert GeminiAdapter().parse(json.dumps({"response": "hi"})) == "hi"

    def test_plain_text_is_kept_as_it_is(self) -> None:
        assert ClaudeAdapter().parse("  plain\n") == "plain"
        assert CodexAdapter().parse("  plain\n") == "plain"

    def test_json_without_the_field_is_an_error(self) -> None:
        with pytest.raises(AgentError, match="result"):
            ClaudeAdapter().parse(json.dumps({"other": 1}))


class TestDetect:
    def test_a_missing_binary_is_not_found(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("PATH", "")
        assert not get_adapter("claude").detect().found

    def test_a_working_binary_reports_its_version(self, fakes: Path) -> None:
        info = get_adapter("gemini").detect()
        assert (info.found, info.version) == (True, "fake 1.2.3")

    def test_a_binary_that_cannot_start_is_not_found_and_says_why(
        self, fakes: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("FAKE_MODE", "broken")
        info = get_adapter("codex").detect()
        assert not info.found and "cannot start" in info.problem

    def test_an_unknown_name_is_an_error(self) -> None:
        with pytest.raises(AgentError, match="unknown agent"):
            get_adapter("gpt")


class TestAgentRunner:
    @pytest.mark.parametrize("name", sorted(ADAPTERS))
    def test_each_adapter_returns_the_answer(self, fakes: Path, name: str) -> None:
        assert AgentRunner(get_adapter(name)).ask("question") == "the answer"

    def test_the_prompt_goes_on_stdin_in_an_empty_folder(
        self, fakes: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        log = tmp_path / "log.json"
        monkeypatch.setenv("FAKE_LOG", str(log))
        monkeypatch.chdir(tmp_path)
        (tmp_path / "secret.txt").write_text("x")
        AgentRunner(get_adapter("claude")).ask("the prompt")
        seen = json.loads(log.read_text())
        assert seen["prompt"] == "the prompt"
        assert seen["entries"] == [] and Path(seen["cwd"]) != tmp_path
        assert "the prompt" not in seen["args"]

    def test_a_failing_agent_is_an_error_with_its_message(
        self, fakes: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("FAKE_MODE", "fail")
        with pytest.raises(AgentError, match=r"exit 3.*boom"):
            AgentRunner(get_adapter("codex")).ask("q")

    def test_a_slow_agent_times_out(
        self, fakes: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("FAKE_MODE", "slow")
        with pytest.raises(AgentError, match="within 1 seconds"):
            AgentRunner(get_adapter("claude"), timeout=1).ask("q")

    def test_a_missing_binary_is_an_error(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("PATH", "")
        with pytest.raises(AgentError, match="not found"):
            AgentRunner(get_adapter("claude")).ask("q")


class TestAgentSettings:
    def test_a_saved_choice_is_read_back_and_cleared(self, tmp_path: Path) -> None:
        settings = AgentSettings(tmp_path)
        assert settings.load() is None
        saved = settings.save("claude")
        assert settings.load() == saved
        assert settings.clear() and settings.load() is None
        assert not settings.clear()

    def test_a_broken_file_reads_as_nothing_chosen(self, tmp_path: Path) -> None:
        (tmp_path / "config.toml").write_text("[agent\nname=", encoding="utf-8")
        assert AgentSettings(tmp_path).load() is None

    def test_a_name_that_could_break_the_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(AgentError):
            AgentSettings(tmp_path).save('x"\n[evil]')


class TestAgentCommand:
    def test_list_shows_each_agent_and_the_choice(
        self, fakes: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert agent_command.run("list") == 0
        out = capsys.readouterr().out
        assert "claude" in out and "fake 1.2.3" in out and "Chosen: none" in out

    def test_use_asks_first_and_saves_on_yes(
        self, fakes: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert agent_command.run("use", "claude", ask=lambda _: "y") == 0
        assert AgentSettings().load().name == "claude"  # type: ignore[union-attr]
        out = capsys.readouterr().out
        assert "tools are off" in out and "sent to the agent's provider" in out

    @pytest.mark.parametrize("answer", ["", "n", "no", "maybe"])
    def test_anything_but_yes_saves_nothing(self, fakes: Path, answer: str) -> None:
        assert agent_command.run("use", "claude", ask=lambda _: answer) == 2
        assert AgentSettings().load() is None

    def test_yes_flag_skips_the_question(self, fakes: Path) -> None:
        def refuse(_: str) -> str:
            raise AssertionError("must not ask")

        assert agent_command.run("use", "gemini", assume_yes=True, ask=refuse) == 0

    def test_an_unknown_or_missing_agent_is_a_usage_error(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        monkeypatch.setenv("GNOST_HOME", str(tmp_path))
        monkeypatch.setenv("PATH", "")
        assert agent_command.run("use", "gpt", assume_yes=True) == 2
        assert agent_command.run("use", "claude", assume_yes=True) == 2
        assert AgentSettings().load() is None

    def test_off_forgets_the_choice(self, fakes: Path) -> None:
        agent_command.run("use", "claude", assume_yes=True)
        assert agent_command.run("off") == 0
        assert AgentSettings().load() is None
