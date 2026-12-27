"""The same project must give the same onboard output on every run, whatever Python's hash seed.

Python randomises string hashing per process, so any output that follows set order differs between
runs. This runs `onboard` in separate processes with different seeds and compares every file it writes.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "package_app"
SEEDS = ("1", "2", "3")


def _onboard(project: Path, seed: str) -> dict[str, str]:
    shutil.rmtree(project / ".gnost", ignore_errors=True)
    env = {**os.environ, "PYTHONHASHSEED": seed, "GNOST_NO_UPDATE_CHECK": "1"}
    subprocess.run(
        [sys.executable, "-m", "gnost.cli.app", "onboard", str(project)]
        + ["--no-progress", "--no-html", "--max-edges", "3"],  # forces folder grouping
        env=env,
        check=True,
        capture_output=True,
    )
    out = project / ".gnost"
    return {
        p.relative_to(out).as_posix(): p.read_text(encoding="utf-8")
        for p in sorted(out.rglob("*"))
        if p.is_file()
    }


def test_onboard_output_does_not_depend_on_the_hash_seed(tmp_path: Path) -> None:
    project = tmp_path / "project"
    shutil.copytree(FIXTURE, project)
    (project / ".git").mkdir()  # keeps the output inside the copy
    runs = [_onboard(project, seed) for seed in SEEDS]
    assert any(name.startswith("flow/") for name in runs[0])
    assert runs[0] == runs[1] == runs[2]
