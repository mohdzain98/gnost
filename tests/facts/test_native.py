"""The bridge to the Rust core: the switch, the store's prefetch and the fallback to Python."""

from __future__ import annotations

from pathlib import Path

import pytest

from gnost.facts import FactsStore, PythonFactsExtractor
from gnost.facts import native
from gnost.facts.native import load_core, read_native

SOURCE = "def my_func(a: int) -> int:\n    return a\n"


def write(tmp_path: Path, name: str, text: str) -> str:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_the_core_can_be_switched_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GNOST_CORE", "python")
    assert load_core() is None


def test_prefetch_does_nothing_when_the_core_is_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GNOST_CORE", "python")
    store = FactsStore([PythonFactsExtractor(style=True)])
    path = write(tmp_path, "a.py", SOURCE)
    assert store.prefetch([path], want_style=True) is False
    facts = store.get(path)
    assert facts is not None and facts.style is not None


def test_facts_are_the_same_with_and_without_the_core(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("gnost._core")
    monkeypatch.delenv("GNOST_CORE", raising=False)
    paths = [write(tmp_path, "a.py", SOURCE), write(tmp_path, "b.py", "def (:\n")]
    with_core = FactsStore([PythonFactsExtractor(style=True)])
    assert with_core.prefetch(paths, want_style=True) is True
    monkeypatch.setenv("GNOST_CORE", "python")
    without = FactsStore([PythonFactsExtractor(style=True)])
    for path in paths:
        assert with_core.get(path) == without.get(path)


def test_a_file_the_core_cannot_read_is_flagged(tmp_path: Path) -> None:
    core = pytest.importorskip("gnost._core")
    found = read_native(core, [str(tmp_path / "missing.py")], True)
    assert found[str(tmp_path / "missing.py")].has_error


def test_a_core_with_another_contract_is_not_used(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    core = pytest.importorskip("gnost._core")
    monkeypatch.delenv("GNOST_CORE", raising=False)
    assert core.CONTRACT == native.CONTRACT
    monkeypatch.setattr(native, "CONTRACT", native.CONTRACT + 1)
    assert load_core() is None
