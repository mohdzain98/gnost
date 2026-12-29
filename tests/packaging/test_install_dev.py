"""`scripts/install_dev.py`: finds Rust, asks before installing it, and installs without it."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType
from typing import Sequence

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "install_dev.py"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("install_dev", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["install_dev"] = module
    spec.loader.exec_module(module)
    return module


install = load()


class Recorder:
    """Stands in for running a command: records it and succeeds."""

    def __init__(self, code: int = 0) -> None:
        self.commands: list[list[str]] = []
        self.code = code

    def __call__(self, command: Sequence[str]) -> int:
        self.commands.append(list(command))
        return self.code

    def installed_rust(self) -> bool:
        return any("sh.rustup.rs" in " ".join(c) for c in self.commands)

    def installed_requirements(self) -> bool:
        return any(
            "-r" in c and c[-1].endswith("requirements-dev.txt") for c in self.commands
        )


@pytest.fixture
def no_cargo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """An environment where cargo is neither on PATH nor in ~/.cargo."""
    empty = tmp_path / "empty-bin"
    empty.mkdir()
    monkeypatch.delenv("CARGO_HOME", raising=False)
    monkeypatch.setattr(install, "link_source_tree", lambda *a, **k: None)
    monkeypatch.setattr(install, "unlink_source_tree", lambda: None)
    return {"PATH": str(empty)}


def fake_cargo(folder: Path) -> Path:
    folder.mkdir(parents=True)
    exe = folder / ("cargo.exe" if os.name == "nt" else "cargo")
    exe.write_text("#!/bin/sh\necho cargo 1.100.1\n")
    exe.chmod(0o755)
    return exe


class TestFindingRust:
    def test_cargo_in_the_rustup_folder_is_found_without_path(
        self, tmp_path: Path, no_cargo: dict[str, str]
    ) -> None:
        exe = fake_cargo(tmp_path / "home" / ".cargo" / "bin")
        assert install.cargo_path(no_cargo, tmp_path / "home") == str(exe)

    def test_nothing_found_is_none(
        self, tmp_path: Path, no_cargo: dict[str, str]
    ) -> None:
        assert install.cargo_path(no_cargo, tmp_path / "home") is None


class TestInstallCommand:
    @pytest.mark.parametrize("system", ["Darwin", "Linux"])
    def test_unix_uses_the_official_script(self, system: str) -> None:
        command = install.rustup_command(system, "x86_64")
        assert command and "https://sh.rustup.rs" in command[-1]

    @pytest.mark.parametrize(
        ("machine", "arch"), [("AMD64", "x86_64"), ("ARM64", "aarch64")]
    )
    def test_windows_downloads_rustup_init_for_the_cpu(
        self, machine: str, arch: str
    ) -> None:
        command = install.rustup_command("Windows", machine)
        assert command and f"win.rustup.rs/{arch}" in command[-1]

    def test_another_system_has_no_automatic_install(self) -> None:
        assert install.rustup_command("Plan9", "x86_64") is None


class TestWithoutCargo:
    def test_yes_installs_rust_then_builds_the_core(
        self,
        tmp_path: Path,
        no_cargo: dict[str, str],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        home = tmp_path / "home"
        run = Recorder()

        def installer(command: Sequence[str]) -> int:
            if "sh.rustup.rs" in " ".join(command):
                fake_cargo(home / ".cargo" / "bin")  # what rustup would have created
            return run(command)

        env = {**no_cargo, "GNOST_SETUP_RUST": "y"}
        code = install.main(env=env, home=home, run=installer, system="Linux")
        assert code == 0 and run.installed_rust() and run.installed_requirements()
        assert "Installing it runs: sh -c curl" in capsys.readouterr().out

    def test_no_installs_without_the_core(
        self,
        tmp_path: Path,
        no_cargo: dict[str, str],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        run = Recorder()
        env = {**no_cargo, "GNOST_SETUP_RUST": "n"}
        code = install.main(env=env, home=tmp_path / "home", run=run, system="Darwin")
        assert code == 0
        assert not run.installed_rust() and not run.installed_requirements()
        assert any(
            "pytest" in " ".join(c) for c in run.commands
        )  # the test dependencies
        assert "Python readers" in capsys.readouterr().out

    def test_no_terminal_means_no(
        self, tmp_path: Path, no_cargo: dict[str, str], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
        run = Recorder()
        install.main(env=no_cargo, home=tmp_path / "home", run=run, system="Linux")
        assert not run.installed_rust()

    def test_a_failed_rust_install_falls_back_to_python(
        self, tmp_path: Path, no_cargo: dict[str, str]
    ) -> None:
        run = Recorder()
        orig = run.__call__

        def failing(command: Sequence[str]) -> int:
            orig(command)
            return 1 if "sh.rustup.rs" in " ".join(command) else 0

        env = {**no_cargo, "GNOST_SETUP_RUST": "y"}
        assert (
            install.main(env=env, home=tmp_path / "home", run=failing, system="Linux")
            == 0
        )
        assert not run.installed_requirements()


class TestWithCargo:
    def test_rust_found_builds_the_core_without_asking(
        self,
        tmp_path: Path,
        no_cargo: dict[str, str],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        home = tmp_path / "home"
        fake_cargo(home / ".cargo" / "bin")
        run = Recorder()
        assert install.main(env=no_cargo, home=home, run=run, system="Linux") == 0
        assert run.installed_requirements() and not run.installed_rust()
        out = capsys.readouterr().out
        assert "Rust found: cargo" in out
        if os.name != "nt":  # a shell-script cargo cannot run on Windows
            assert "Rust found: cargo 1.100.1" in out


class TestCargoVersion:
    def test_a_cargo_that_cannot_run_is_still_found(self, tmp_path: Path) -> None:
        broken = tmp_path / "cargo"
        broken.write_text("not an executable")
        broken.chmod(0o644)
        assert install._version(str(broken)) == "cargo"


class TestDependencies:
    def test_the_package_itself_is_not_in_the_list(self) -> None:
        names = " ".join(install.dependencies()).lower()
        assert "tree-sitter" in names and "pytest" in names and "gnost" not in names

    def test_tools_come_from_requirements_dev(self) -> None:
        args = install.tool_requirements()
        assert any(a.startswith("ruff==") for a in args) and "-e" not in args
