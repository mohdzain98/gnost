"""The top-level help lists every command and its options."""

from __future__ import annotations

import pytest

import gnost.cli.app as app


@pytest.fixture
def help_text(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> str:
    monkeypatch.setattr("sys.argv", ["gnost", "--help"])
    with pytest.raises(SystemExit):
        app.main()
    return capsys.readouterr().out


@pytest.mark.parametrize("command", ["mcp", "skill", "learn", "agent", "changes"])
def test_each_command_has_an_options_section(help_text: str, command: str) -> None:
    assert f"  {command}:\n" in help_text


@pytest.mark.parametrize(
    "option",
    ["--fail-under", "--write-baseline", "--sarif", "--language", "--no-write"],
)
def test_the_analyze_and_changes_options_are_listed(
    help_text: str, option: str
) -> None:
    assert option in help_text


@pytest.mark.parametrize("option", ["--patterns", "--remove"])
def test_the_learn_pattern_options_are_listed(help_text: str, option: str) -> None:
    assert option in help_text


def test_remove_needs_patterns(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setattr("sys.argv", ["gnost", "learn", "--remove", "1"])
    assert app.main() == 2
    assert "--remove needs --patterns" in capsys.readouterr().err
