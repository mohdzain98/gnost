"""The Makefile: its commands find the tools in `.venv` without activating it."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

MAKEFILE = Path(__file__).resolve().parents[2] / "Makefile"

pytestmark = pytest.mark.skipif(
    os.name == "nt" or shutil.which("make") is None,
    reason="needs make and a .venv/bin folder",
)


def print_path_script(target: Path) -> None:
    """Write a stand-in for Python that prints the PATH it was started with."""
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('#!/bin/sh\necho "$PATH"\n', encoding="utf-8")
    target.chmod(0o755)


def path_seen_by_make(folder: Path, *args: str) -> list[str]:
    """The PATH entries a command of `make version` gets in this folder."""
    shutil.copy(MAKEFILE, folder / "Makefile")
    # `make test` hands its own variables down; they must not reach this make.
    inherited = ("PYTHON", "MAKEFLAGS", "MFLAGS", "MAKELEVEL", "MAKEOVERRIDES")
    env = {k: v for k, v in os.environ.items() if k not in inherited}
    env["PATH"] = "/usr/bin:/bin"
    make = shutil.which("make")
    assert make
    done = subprocess.run(
        [make, "-s", "version", *args],
        cwd=folder,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return done.stdout.strip().split(os.pathsep)


def test_commands_find_the_tools_in_venv_without_activating_it(tmp_path: Path) -> None:
    print_path_script(tmp_path / ".venv" / "bin" / "python")
    first, *rest = path_seen_by_make(tmp_path)
    assert os.path.isabs(first)
    assert os.path.samefile(first, tmp_path / ".venv" / "bin")
    assert rest == ["/usr/bin", "/bin"]


def test_path_is_unchanged_when_there_is_no_venv(tmp_path: Path) -> None:
    script = tmp_path / "print-path"
    print_path_script(script)
    assert path_seen_by_make(tmp_path, f"PYTHON={script}") == ["/usr/bin", "/bin"]
