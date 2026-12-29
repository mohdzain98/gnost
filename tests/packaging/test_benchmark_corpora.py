"""The benchmark corpus builder: exact pins, commands, clean failure and skipping what exists."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import List

import pytest

ROOT = Path(__file__).resolve().parents[2]


def script() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "benchmark_corpora", ROOT / "scripts" / "bench" / "corpora.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look the module up by name
    spec.loader.exec_module(module)
    return module


class Recorder:
    """A runner that records commands and mimics what git clone leaves behind."""

    def __init__(self) -> None:
        self.commands: List[List[str]] = []

    def __call__(self, cmd: List[str], cwd: Path) -> None:
        self.commands.append(cmd)
        if "clone" in cmd:
            (Path(cmd[-1]) / ".git").mkdir(parents=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    package = tmp_path / "repo" / "gnost"
    package.mkdir(parents=True)
    (package / "a.py").write_text("x = 1\n")
    (package / "__pycache__").mkdir()
    (package / "__pycache__" / "a.pyc").write_text("")
    return tmp_path / "repo"


def test_every_package_is_pinned_to_one_exact_version() -> None:
    mod = script()
    assert all("==" in p for p in mod.PY_PACKAGES)
    assert all(p.rsplit("@", 1)[1][0].isdigit() for p in mod.NPM_PACKAGES)
    assert mod.JAVA_REPO[1].startswith("v")


def test_each_corpus_is_built_once_and_made_a_git_repository(
    tmp_path: Path, repo: Path
) -> None:
    mod = script()
    run = Recorder()
    builder = mod.CorpusBuilder(tmp_path / "out", repo, run)
    folders = [builder.build(c) for c in mod.CORPORA]
    assert [f.name for f in folders] == ["py-small", "py-large", "jsts", "java"]
    assert (folders[0] / "a.py").exists() and not (folders[0] / "__pycache__").exists()
    inits = [c for c in run.commands if c[:2] == ["git", "init"]]
    assert len(inits) == 4
    pip = next(c for c in run.commands if "pip" in c)
    assert pip[pip.index("--target") + 2 :] == list(mod.PY_PACKAGES)
    packs = [c[2] for c in run.commands if "pack" in c]
    assert packs == list(mod.NPM_PACKAGES)
    run.commands.clear()
    builder.build(mod.CORPORA[0])  # already there: nothing runs again
    assert run.commands == []


def test_a_failed_build_leaves_no_folder_behind(tmp_path: Path, repo: Path) -> None:
    mod = script()

    def broken(cmd: List[str], cwd: Path) -> None:
        raise RuntimeError("network down")

    builder = mod.CorpusBuilder(tmp_path / "out", repo, broken)
    with pytest.raises(RuntimeError):
        builder.build(mod.CORPORA[1])
    assert not (tmp_path / "out" / "py-large").exists()


def test_source_files_are_counted_apart_from_all_files(tmp_path: Path) -> None:
    mod = script()
    (tmp_path / "a.py").write_text("")
    (tmp_path / "b.ts").write_text("")
    (tmp_path / "c.txt").write_text("")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "d.py").write_text("")
    assert mod.count_files(tmp_path) == (2, 3)


def test_a_folder_with_read_only_files_is_removed(tmp_path: Path) -> None:
    mod = script()
    folder = tmp_path / "repo" / ".git" / "objects"
    folder.mkdir(parents=True)
    pack = folder / "pack-1.idx"
    pack.write_text("x")
    pack.chmod(0o444)
    folder.chmod(0o555)  # a read-only folder stops the delete on every system
    mod.remove_tree(tmp_path / "repo")
    assert not (tmp_path / "repo").exists()
    mod.remove_tree(tmp_path / "repo")  # already gone: nothing to do
