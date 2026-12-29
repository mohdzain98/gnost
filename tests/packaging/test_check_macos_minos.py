"""The macOS minimum-version check: parsing, Mach-O detection, wheel names and the exit code."""

from __future__ import annotations

import importlib.util
import sys
import zipfile
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[2]
MACHO = bytes.fromhex("cffaedfe") + b"\x00" * 16
BUILD_11 = "Load command 1\n      cmd LC_BUILD_VERSION\n    platform MACOS\n       minos 11.0\n         sdk 26.1\n"
BUILD_14 = BUILD_11.replace("11.0", "14.0")
OLD_STYLE = "Load command 1\n      cmd LC_VERSION_MIN_MACOSX\n  cmdsize 16\n    version 10.9\n       sdk 10.9\n"


def script() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "check_macos_minos", ROOT / "scripts" / "check" / "macos_minos.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def reader_for(outputs: dict):
    return lambda path: outputs.get(path.name, "")


def test_parse_build_reads_minos_and_the_older_version_command() -> None:
    mod = script()
    assert mod.parse_build(BUILD_11) == (11, 0)
    assert mod.parse_build(OLD_STYLE) == (10, 9)
    assert mod.parse_build("not a mach-o file") is None


def test_parse_build_takes_the_highest_of_a_universal_binary() -> None:
    both = BUILD_11 + BUILD_11.replace("11.0", "10.13")
    assert script().parse_build(both) == (11, 0)


def test_a_folder_passes_when_every_file_is_at_or_under_the_limit(
    tmp_path: Path,
) -> None:
    mod = script()
    (tmp_path / "core.so").write_bytes(MACHO)
    (tmp_path / "notes.txt").write_text("text, never read")
    assert mod.check([tmp_path], (11, 0), reader_for({"core.so": BUILD_11})) == []


def test_a_file_that_needs_a_newer_macos_is_reported(tmp_path: Path) -> None:
    mod = script()
    (tmp_path / "new.so").write_bytes(MACHO)
    problems = mod.check([tmp_path], (11, 0), reader_for({"new.so": BUILD_14}))
    assert len(problems) == 1 and "needs macOS 14.0" in problems[0]


def test_files_without_a_mach_o_header_are_not_asked_to_vtool(tmp_path: Path) -> None:
    mod = script()
    (tmp_path / "script.py").write_text("print()")
    asked = []
    mod.check([tmp_path], (11, 0), lambda p: asked.append(p) or BUILD_14)
    assert asked == []


def make_wheel(folder: Path, name: str, member: str) -> Path:
    wheel = folder / name
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr(member, MACHO)
    return wheel


def test_a_wheel_is_checked_by_its_name_and_by_its_files(tmp_path: Path) -> None:
    mod = script()
    good = make_wheel(
        tmp_path, "gnost-1-cp39-abi3-macosx_11_0_arm64.whl", "gnost/_core.abi3.so"
    )
    assert mod.check([good], (11, 0), reader_for({"_core.abi3.so": BUILD_11})) == []
    named = make_wheel(
        tmp_path, "gnost-1-cp39-abi3-macosx_15_0_arm64.whl", "gnost/_core.abi3.so"
    )
    problems = mod.check([named], (11, 0), reader_for({"_core.abi3.so": BUILD_11}))
    assert any("file name says macOS 15.0" in p for p in problems)
    inside = make_wheel(
        tmp_path, "gnost-2-cp39-abi3-macosx_11_0_x86_64.whl", "gnost/_core.abi3.so"
    )
    assert mod.check([inside], (11, 0), reader_for({"_core.abi3.so": BUILD_14}))


def test_wheels_in_a_folder_are_found(tmp_path: Path) -> None:
    mod = script()
    make_wheel(
        tmp_path, "gnost-1-cp39-abi3-macosx_11_0_arm64.whl", "gnost/_core.abi3.so"
    )
    assert mod.check([tmp_path], (11, 0), reader_for({"_core.abi3.so": BUILD_14}))


def test_main_returns_one_on_a_problem_and_two_on_bad_input(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    mod = script()
    (tmp_path / "new.so").write_bytes(MACHO)
    monkeypatch.setattr(mod, "read_vtool", lambda path: BUILD_14)
    assert mod.main(["x", "11.0", str(tmp_path)]) == 1
    assert "FAILED" in capsys.readouterr().out
    assert mod.main(["x", "11.0", str(tmp_path / "missing")]) == 2
    assert mod.main(["x"]) == 2


@pytest.mark.skipif(sys.platform != "darwin", reason="vtool is a macOS tool")
def test_the_real_vtool_reads_this_python() -> None:
    mod = script()
    needed = mod.parse_build(mod.read_vtool(Path(sys.executable).resolve()))
    assert needed is None or needed[0] >= 10
