"""The MCP command `gnost skill` prints works when `gnost` is old, or not on the PATH."""

from __future__ import annotations

from pathlib import Path

import pytest

from gnost.cli.commands import skill as skill_command


def where(monkeypatch: pytest.MonkeyPatch, found: dict[str, str]) -> None:
    monkeypatch.setattr("shutil.which", lambda name: found.get(name))


def test_via_uvx_it_pins_the_version_and_gives_full_paths(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    where(monkeypatch, {"uvx": "/home/me/.local/bin/uvx", "gnost": "/shims/gnost"})
    monkeypatch.setattr("sys.argv", ["/cache/uv/archive/bin/gnost"])
    monkeypatch.setattr(skill_command, "__version__", "0.9.1")
    hint = skill_command.mcp_hint(tmp_path)
    assert (
        f"claude mcp add gnost -- /home/me/.local/bin/uvx gnost@0.9.1 mcp {tmp_path}"
        in hint
    )
    assert "inside the project" in hint and "/mcp" in hint


def test_a_gnost_on_the_path_that_is_running_keeps_the_plain_command(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    exe = tmp_path / "gnost"
    exe.write_text("")
    where(monkeypatch, {"uvx": "/bin/uvx", "gnost": str(exe)})
    monkeypatch.setattr("sys.argv", [str(exe)])
    assert "claude mcp add gnost -- gnost mcp ." in skill_command.mcp_hint(tmp_path)


def test_a_pre_release_is_not_pinned_because_uvx_cannot_find_it(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    where(monkeypatch, {"uvx": "/bin/uvx"})
    monkeypatch.setattr("sys.argv", ["/cache/gnost"])
    monkeypatch.setattr(skill_command, "__version__", "0.9.1rc1")
    assert "-- gnost mcp ." in skill_command.mcp_hint(tmp_path)


def test_without_uvx_it_keeps_the_plain_command(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    where(monkeypatch, {})
    monkeypatch.setattr("sys.argv", ["/cache/gnost"])
    assert "-- gnost mcp ." in skill_command.mcp_hint(tmp_path)


def test_a_path_with_spaces_is_quoted(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    where(monkeypatch, {"uvx": "/bin/uvx"})
    monkeypatch.setattr("sys.argv", ["/cache/gnost"])
    monkeypatch.setattr("sys.platform", "linux")
    monkeypatch.setattr(skill_command, "__version__", "0.9.1")
    project = tmp_path / "my project"
    assert f"'{project}'" in skill_command.mcp_hint(project)
