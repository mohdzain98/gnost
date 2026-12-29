"""A GNOST without its Rust core says so in one line and exits with the usage code, no traceback."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from gnost.cli import main
from gnost.facts import native


def test_a_missing_core_is_reported_in_one_line(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    (tmp_path / "a.py").write_text("import os\n", encoding="utf-8")

    def missing() -> object:
        raise native.CoreMissingError("the Rust core (gnost._core) is not installed")

    monkeypatch.setattr(native, "load_core", missing)
    monkeypatch.setenv("GNOST_NO_UPDATE_CHECK", "1")
    monkeypatch.setattr(
        sys, "argv", ["gnost", "onboard", str(tmp_path), "--no-progress"]
    )
    assert main() == 2
    err = capsys.readouterr().err
    assert err.startswith("gnost: the Rust core") and "Traceback" not in err
