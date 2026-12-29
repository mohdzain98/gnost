"""gnost_core/Cargo.toml carries gnost's version: maturin takes the wheel's version from it."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "channel_versions", ROOT / "scripts" / "release" / "channel_versions.py"
)
channel_versions = importlib.util.module_from_spec(spec)
spec.loader.exec_module(channel_versions)


def test_cargo_version_equals_the_gnost_version() -> None:
    text = (ROOT / "gnost_core" / "Cargo.toml").read_text(encoding="utf-8")
    cargo = re.search(r'(?m)^version = "([^"]+)"', text).group(1)
    expected = channel_versions.to_npm(channel_versions.read_version())
    assert cargo == expected, (
        "set the version in gnost_core/Cargo.toml with __version__"
    )
