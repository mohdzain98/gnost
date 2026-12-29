"""The core's facts must equal the saved ones in `fixtures/facts/golden.json`.

The golden file was frozen from the Python readers before they were removed. If the core changes
a fact on purpose, rerun with `GNOST_UPDATE_GOLDEN=1`, then review the diff of the JSON file.
"""

from __future__ import annotations

import dataclasses
import json
import os
from pathlib import Path
from typing import Any

import pytest

from gnost.facts.native import NativeFacts, read_native
from gnost.languages.java import JavaAdapter
from gnost.languages.javascript import JavaScriptAdapter
from gnost.languages.typescript import TypeScriptAdapter

core = pytest.importorskip("gnost._core")

GOLDEN_PATH = Path(__file__).resolve().parents[1] / "fixtures" / "facts" / "golden.json"
GOLDEN = (
    json.loads(GOLDEN_PATH.read_text(encoding="utf-8")) if GOLDEN_PATH.exists() else {}
)
UPDATE = bool(os.environ.get("GNOST_UPDATE_GOLDEN"))


def normalise(value: Any, root: Path) -> Any:
    """Plain JSON values with the temporary folder taken out of every string."""
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return normalise(dataclasses.asdict(value), root)
    if isinstance(value, dict):
        return {normalise(k, root): normalise(v, root) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [normalise(v, root) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted(normalise(v, root) for v in value)
    if isinstance(value, str):
        return value.replace(f"{root}{os.sep}", "").replace(str(root), "")
    return value


def symbols(found: Any) -> Any:
    """The call-graph symbols as plain values, with the order of every dict."""
    if found is None:
        return None
    return {
        "functions": [
            (
                q,
                f.file,
                f.qualname,
                f.line,
                [(c.kind, c.base, c.name, c.line) for c in f.calls],
            )
            for q, f in found.functions.items()
        ],
        "classes": list(found.classes.items()),
        "imports": list(found.imports.items()),
    }


def describe(facts: Any) -> dict[str, Any]:
    """The facts of one Python file as plain values (ImportEdge has no equality)."""
    signals = facts.signals
    return {
        "has_error": facts.has_error,
        "loc": facts.loc,
        "generated": getattr(facts, "generated", None),
        "complexity": facts.estimated_complexity,
        "imports": [
            (e.target, tuple(e.names), e.level, e.deferred) for e in facts.imports
        ],
        "entry_reasons": tuple(facts.entry_reasons),
        "imported": sorted(signals.imported) if signals else None,
        "called": sorted(signals.called) if signals else None,
        "symbols": symbols(facts.symbols),
        "routes": facts.routes,
        "measures": (facts.measures.complexity, facts.measures.silent_handlers)
        if facts.measures
        else None,
    }


def write(folder: Path, name: str, source: str) -> Path:
    path = folder / name
    path.write_bytes(source.encode())
    return path


def python_facts(folder: Path, name: str, source: str) -> Any:
    path = write(folder, f"{name}.py", source)
    native: NativeFacts = read_native(core, [str(path)], False)[str(path)]
    return normalise(describe(native), folder)


def python_style(folder: Path, name: str, source: str) -> Any:
    path = write(folder, f"s_{name}.py", source)
    (raw,) = core.extract([str(path)], True)
    counts = {g: dict(sorted(o.items())) for g, o in sorted((raw.style or {}).items())}
    return {"has_error": raw.has_error, "counts": counts}


def source_facts(folder: Path, name: str, source: str) -> Any:
    """Imports and entry reasons of a JavaScript, TypeScript or Java file, read by the core."""
    path = write(folder, name, source)
    if path.suffix == ".java":
        adapter: Any = JavaAdapter()
    elif path.suffix in (".ts", ".tsx"):
        adapter = TypeScriptAdapter()
    else:
        adapter = JavaScriptAdapter()
    adapter.native.prefetch([str(path)])
    imports = adapter.detect_imports(str(path), source)
    entries = adapter.detect_entry_points([str(path)])
    return normalise(
        [[(e.target, e.deferred) for e in imports], [e.reason for e in entries]],
        folder,
    )


READERS = {
    "python": lambda folder, name, case: python_facts(folder, name, case["source"]),
    "python_style": lambda folder, name, case: python_style(
        folder, name, case["source"]
    ),
    "ecmascript": lambda folder, name, case: source_facts(folder, name, case["source"]),
    "java": lambda folder, name, case: source_facts(folder, name, case["source"]),
}
EXPECTED = {
    "python": "facts",
    "python_style": None,
    "ecmascript": "expected",
    "java": "expected",
}
CASES = [(kind, name) for kind in READERS for name in sorted(GOLDEN.get(kind, {}))]


def refresh(tmp_path: Path) -> None:
    """Rewrite the golden file from what the core reads now."""
    for kind, name in CASES:
        case = GOLDEN[kind][name]
        got = json.loads(json.dumps(READERS[kind](tmp_path, name, case)))
        if kind == "python":
            case["facts"] = got
        elif kind == "python_style":
            case.update(got)
        else:
            case["expected"] = got
    GOLDEN_PATH.write_text(
        json.dumps(GOLDEN, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


@pytest.mark.parametrize(("kind", "name"), CASES)
def test_the_core_gives_the_saved_facts(tmp_path: Path, kind: str, name: str) -> None:
    if UPDATE:
        pytest.skip("golden file is being rewritten")
    case = GOLDEN[kind][name]
    got = json.loads(json.dumps(READERS[kind](tmp_path, name, case)))
    if kind == "python_style":
        assert got == {"has_error": case["has_error"], "counts": case["counts"]}
    else:
        assert got == case[EXPECTED[kind]]


@pytest.mark.skipif(not UPDATE, reason="set GNOST_UPDATE_GOLDEN=1 to rewrite")
def test_rewrite_the_golden_file(tmp_path: Path) -> None:
    refresh(tmp_path)
