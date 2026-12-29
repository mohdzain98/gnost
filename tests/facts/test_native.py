"""The bridge to the Rust core: loading it, reading in chunks, and files it cannot read."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import gnost
from gnost.facts import FactsStore, native
from gnost.facts.native import CoreMissingError, load_core, read_native

core = pytest.importorskip("gnost._core")

SOURCE = "def my_func(a: int) -> int:\n    return a\n"


def write(tmp_path: Path, name: str, text: str) -> str:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_the_core_loads() -> None:
    assert load_core() is core


def test_a_core_with_another_contract_is_refused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert core.CONTRACT == native.CONTRACT
    monkeypatch.setattr(native, "CONTRACT", native.CONTRACT + 1)
    with pytest.raises(CoreMissingError, match="contract"):
        load_core()


def test_a_missing_core_says_how_to_get_it(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "gnost._core", None)
    monkeypatch.delattr(
        gnost, "_core"
    )  # `from gnost import _core` finds the attribute first
    with pytest.raises(CoreMissingError, match="not installed"):
        load_core()


def test_a_file_the_core_cannot_read_is_flagged(tmp_path: Path) -> None:
    missing = str(tmp_path / "missing.py")
    assert read_native(core, [missing], True)[missing].has_error
    assert FactsStore().get(missing) is None  # the store leaves it out


def test_results_keep_the_order_of_the_paths(tmp_path: Path) -> None:
    paths = [write(tmp_path, f"m{i}.py", "x = 1\n" * i) for i in range(20)]
    assert [raw.path for raw in core.extract(paths, True)] == paths


def test_the_line_count_is_the_one_of_code_lines(tmp_path: Path) -> None:
    path = write(tmp_path, "lines.py", "def a_b():\r\n    '''d'''\r\n\r\nx = 1\r\n")
    (raw,) = core.extract([path], False)
    assert raw.loc == 3  # blank lines are not counted


@pytest.mark.parametrize(
    "raw", [b"x = 1\x00\n", b"def (:\n"], ids=["null-byte", "syntax-error"]
)
def test_a_file_that_does_not_parse_is_flagged(tmp_path: Path, raw: bytes) -> None:
    path = tmp_path / "raw.py"
    path.write_bytes(raw)
    assert core.extract([str(path)], True)[0].has_error


def test_brackets_nested_past_the_limit_of_python_are_flagged_not_a_crash(
    tmp_path: Path,
) -> None:
    deep = "x = " + "[" * 5000 + "1" + "]" * 5000 + "\n"
    path = write(tmp_path, "deep.py", deep)
    assert core.extract([path], True)[0].has_error


def test_a_very_long_expression_is_read_without_overflowing_the_stack(
    tmp_path: Path,
) -> None:
    path = write(tmp_path, "chain.py", "x = " + " + ".join(["1"] * 50_000) + "\n")
    assert not core.extract([path], True)[0].has_error


def test_bad_bytes_are_dropped_like_a_lossy_read(tmp_path: Path) -> None:
    path = tmp_path / "bytes.py"
    path.write_bytes(b"import a\n\xff\xfe\nimport b  # \xc3\n")
    facts = FactsStore().get(str(path))
    assert facts is not None and [e.target for e in facts.imports] == ["a", "b"]


def test_paths_are_read_in_chunks_that_can_be_changed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    paths = [f"f{i}.py" for i in range(10)]
    monkeypatch.setenv("GNOST_READ_CHUNK", "4")
    assert [len(c) for c in native.chunks(paths)] == [4, 4, 2]
    monkeypatch.setenv("GNOST_READ_CHUNK", "0")
    assert [len(c) for c in native.chunks(paths)] == [10]
    monkeypatch.setenv("GNOST_READ_CHUNK", "not a number")
    assert [len(c) for c in native.chunks(paths)] == [10]  # under the default size
    monkeypatch.delenv("GNOST_READ_CHUNK")
    assert [len(c) for c in native.chunks([])] == []


def test_a_read_in_chunks_gives_the_same_facts_as_one_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    paths = [
        write(tmp_path, f"m{i}.py", SOURCE.replace("my_func", f"f{i}"))
        for i in range(9)
    ]
    monkeypatch.setenv("GNOST_READ_CHUNK", "0")
    whole = read_native(core, paths, True)
    monkeypatch.setenv("GNOST_READ_CHUNK", "2")
    assert read_native(core, paths, True) == whole
    assert list(whole) == paths


def test_a_source_file_is_read_when_the_scan_did_not_prefetch_it(
    tmp_path: Path,
) -> None:
    path = write(tmp_path, "a.js", "import a from 'a';\n")
    sources = native.NativeSources()
    assert sources.get(path) is None
    found = sources.read(path)
    assert found is not None and found.imports == (("a", False),)
    assert sources.read(str(tmp_path / "gone.js")) is None
