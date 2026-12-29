"""Tests for file facts: the core reads each Python file once, and every consumer shares the result.

The facts store and the consumers (adapter, route finder, call graph, caution scorer)
are checked here; the golden snapshots in test_onboard_snapshots.py pin that nothing they produce changed.
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Dict, List

import pytest

from gnost.core.callgraph import build_call_graph
from gnost.core.caution import collect_metrics
from gnost.core.graph import DependencyGraph
from gnost.core.resolver import ImportResolver
from gnost.facts import FactsStore, FileFacts
from gnost.languages.python import PythonAdapter
from gnost.routes import find_routes
from gnost.scanner.engine import ScannerEngine

APP = '''\
"""A small web app."""
import os
from typing import TYPE_CHECKING

from fastapi import FastAPI
from . import helpers

if TYPE_CHECKING:
    from .models import Model

app = FastAPI()


@app.get("/ping")
def ping() -> str:
    import json  # deferred: inside a function
    try:
        return json.dumps(helpers.pong())
    except Exception:
        pass


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app)
'''


def _project(root: Path, files: Dict[str, str]) -> Path:
    for name, text in files.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    return root


def facts_of(folder: Path, name: str, source: str) -> FileFacts:
    """The facts the core reads from a file holding `source`."""
    path = folder / name
    path.write_text(source, encoding="utf-8")
    facts = FactsStore().get(str(path))
    assert facts is not None
    return facts


class TestFileFacts:
    """One read of a `.py` file yields all its facts."""

    def test_the_facts_of_one_file(self, tmp_path: Path) -> None:
        facts = facts_of(tmp_path, "app.py", APP)
        assert isinstance(facts, FileFacts) and not facts.has_error
        imports = {(e.target, e.level, e.deferred) for e in facts.imports}
        assert ("os", 0, False) in imports and ("json", 0, True) in imports
        assert ("fastapi", 0, False) in imports and ("", 1, False) in imports
        assert ("models", 1, True) in imports  # under TYPE_CHECKING: not run at load
        assert [e.target for e in facts.imports] == sorted(
            e.target for e in facts.imports
        )
        assert facts.entry_reasons == (
            "__main__ guard",
            "FastAPI app initialization",
            "uvicorn.run",
        )
        assert facts.signals is not None
        assert {"os", "fastapi", "uvicorn"} <= facts.signals.imported
        assert "FastAPI" in facts.signals.called
        assert facts.routes is not None and facts.routes.decls[0].path == "/ping"
        assert facts.symbols is not None and "ping" in facts.symbols.functions
        assert facts.measures is not None and facts.measures.silent_handlers == 1
        assert facts.loc == len([line for line in APP.splitlines() if line.strip()])
        assert not facts.generated

    def test_a_file_that_does_not_parse_still_has_facts(self, tmp_path: Path) -> None:
        source = "import os\nfrom . import x\n\nif __name__ == '__main__':\n    print 'py2'\n"
        facts = facts_of(tmp_path, "old.py", source)
        assert facts.has_error
        assert {(e.target, e.level) for e in facts.imports} == {("os", 0), ("", 1)}
        assert facts.entry_reasons == ("__main__ guard",)
        assert facts.signals is None and facts.routes is None
        assert facts.symbols is None and facts.measures is None
        assert facts.estimated_complexity > 0  # the caution scorer falls back to this


class TestFactsStore:
    """The store reads each file once and keeps the result."""

    def test_the_store_reads_each_file_once(self, tmp_path: Path) -> None:
        target = tmp_path / "app.py"
        target.write_text(APP, encoding="utf-8")
        store = FactsStore()
        first = store.get(str(target))
        assert first is not None and store.get(str(target)) is first
        assert store.has_native(str(target))

    def test_missing_and_other_files_have_no_facts(self, tmp_path: Path) -> None:
        store = FactsStore()
        (tmp_path / "notes.txt").write_text("import os", encoding="utf-8")
        assert store.get(str(tmp_path / "gone.py")) is None  # unreadable
        assert store.get(str(tmp_path / "notes.txt")) is None  # not Python
        assert store.handles("x.py") and not store.handles("x.js")

    def test_a_prefetch_reads_many_files_before_they_are_asked_for(
        self, tmp_path: Path
    ) -> None:
        paths = []
        for index in range(3):
            path = tmp_path / f"m{index}.py"
            path.write_text(f"import mod{index}\n", encoding="utf-8")
            paths.append(str(path))
        store = FactsStore()
        store.prefetch(paths + [str(tmp_path / "a.txt")])
        assert all(store.has_native(p) for p in paths)
        facts = store.get(paths[1])
        assert facts is not None and [e.target for e in facts.imports] == ["mod1"]

    def test_a_store_made_for_style_counts_them(self, tmp_path: Path) -> None:
        path = tmp_path / "s.py"
        path.write_text("def a_b():\n    return 1\n", encoding="utf-8")
        assert FactsStore().get(str(path)).style is None
        counted = FactsStore(style=True).get(str(path))
        assert counted is not None and counted.style is not None


class TestFactsInAScan:
    """A scan shares one store between the adapter and the consumers."""

    def test_a_scan_never_parses_python_in_python(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = _project(
            tmp_path,
            {
                "pkg/__init__.py": "",
                "pkg/app.py": APP,
                "pkg/helpers.py": "def pong():\n    return {'ok': True}\n",
                "pkg/models.py": "class Model:\n    pass\n",
                "pkg/broken.py": "def broken(:\n",
            },
        )
        parses: List[str] = []
        real = ast.parse
        monkeypatch.setattr(
            ast, "parse", lambda *a, **k: parses.append("p") or real(*a, **k)
        )

        scan = ScannerEngine([PythonAdapter()]).scan(
            str(root)
        )  # entry points, framework, imports
        scan.routes = find_routes(scan)  # route finder
        resolver = ImportResolver(str(root), scan.files)
        build_call_graph(scan, resolver)  # call graph
        graph = DependencyGraph()
        collect_metrics(scan, graph, [])  # caution scorer

        files = [f for f in scan.files if f.language == "python"]
        assert len(files) == 5
        assert parses == []  # the core read every file, the broken one included
        assert scan.facts is not None

    def test_consumers_give_the_same_answers_from_facts(self, tmp_path: Path) -> None:
        root = _project(
            tmp_path, {"app.py": APP, "helpers.py": "def pong():\n    return 1\n"}
        )
        scan = ScannerEngine([PythonAdapter()]).scan(str(root))
        # the scanner sorts entry points itself; here only what is found matters
        assert sorted(e.reason for e in scan.entry_points) == sorted(
            ["__main__ guard", "FastAPI app initialization", "uvicorn.run"]
        )
        assert scan.framework == "FastAPI"
        assert [r.path for r in find_routes(scan)] == ["/ping"]
        metrics = {
            Path(m.path).name: m for m in collect_metrics(scan, DependencyGraph(), [])
        }
        assert metrics["app.py"].silent_handlers == 1
        assert (
            metrics["app.py"].complexity is not None
            and not metrics["app.py"].complexity_estimated
        )

    def test_a_scan_result_built_by_hand_gets_a_store_when_asked(
        self, tmp_path: Path
    ) -> None:
        from gnost.scanner.models import FileInfo, ScanResult

        target = tmp_path / "x.py"
        target.write_text("def f():\n    return 1\n", encoding="utf-8")
        scan = ScanResult(
            str(tmp_path),
            {"python": 1},
            [FileInfo(str(target), "python", [])],
            [],
            None,
        )
        assert scan.facts is None
        assert scan.facts_store().get(str(target)) is not None
        assert scan.facts is not None  # kept for the next consumer

    def test_every_scan_starts_with_a_fresh_store(self, tmp_path: Path) -> None:
        root = _project(tmp_path, {"a.py": "import os\n"})
        engine = ScannerEngine([PythonAdapter()])
        first = engine.scan(str(root))
        (root / "a.py").write_text("import sys\n", encoding="utf-8")
        second = engine.scan(str(root))
        assert first.facts is not second.facts
        assert [e.target for e in second.files[0].imports] == [
            "sys"
        ]  # not the stale facts
