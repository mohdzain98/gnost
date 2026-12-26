"""Imports, entry-point reasons and framework signals of one Python file.

One walk of a parsed tree gives all three. Files that do not parse (syntax errors, Python 2)
fall back to text patterns for imports and entry reasons, as the adapter always did.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from typing import FrozenSet, List, Tuple

from gnost.languages.base import ImportEdge

_MAIN_GUARD_RE = re.compile(r"""if\s+__name__\s*==\s*['"]__main__['"]""")


@dataclass(frozen=True)
class FrameworkSignals:
    """What a file imports (top-level module names) and which calls it makes, for a framework guess."""

    imported: FrozenSet[str]
    called: FrozenSet[str]


def is_main_guard(test: ast.expr) -> bool:
    """`__name__ == "__main__"` in either order."""
    if not (
        isinstance(test, ast.Compare)
        and len(test.ops) == 1
        and isinstance(test.ops[0], ast.Eq)
    ):
        return False
    sides = [test.left, test.comparators[0]]
    has_name = any(isinstance(n, ast.Name) and n.id == "__name__" for n in sides)
    has_main = any(isinstance(n, ast.Constant) and n.value == "__main__" for n in sides)
    return has_name and has_main


def call_name(call: ast.Call) -> str:
    """`FastAPI(...)` -> "FastAPI", `fastapi.FastAPI()` -> "FastAPI", `uvicorn.run()` -> "uvicorn.run"."""
    func = call.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        if isinstance(func.value, ast.Name) and func.value.id == "uvicorn":
            return f"uvicorn.{func.attr}"
        return func.attr
    return ""


def read_signals(tree: ast.AST) -> Tuple[bool, FrameworkSignals]:
    """(has a `__main__` guard, framework signals) from one walk of the tree."""
    guard = False
    imported: set = set()
    called: set = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            guard = guard or is_main_guard(node.test)
        elif isinstance(node, ast.Call):
            called.add(call_name(node))
        elif isinstance(node, ast.Import):
            imported.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            imported.add(node.module.split(".")[0])
    return guard, FrameworkSignals(frozenset(imported), frozenset(called))


def entry_reasons(guard: bool, signals: FrameworkSignals) -> Tuple[str, ...]:
    """Why a file starts the app. Real syntax only: text that merely mentions `Flask(` does not count."""
    reasons: List[str] = []
    if guard:
        reasons.append("__main__ guard")
    if "FastAPI" in signals.called:
        reasons.append("FastAPI app initialization")
    if "Flask" in signals.called:
        reasons.append("Flask app initialization")
    if "uvicorn.run" in signals.called:
        reasons.append("uvicorn.run")
    return tuple(reasons)


def entry_reasons_regex(content: str) -> Tuple[str, ...]:
    """The entry reasons of a file that does not parse, from its text."""
    reasons = []
    if _MAIN_GUARD_RE.search(content):
        reasons.append("__main__ guard")
    if re.search(r"FastAPI\s*\(", content):
        reasons.append("FastAPI app initialization")
    if re.search(r"Flask\s*\(", content):
        reasons.append("Flask app initialization")
    if re.search(r"uvicorn\.run", content):
        reasons.append("uvicorn.run")
    return tuple(reasons)


def _is_type_checking(test: ast.expr) -> bool:
    """`TYPE_CHECKING` or `typing.TYPE_CHECKING`, the guard for imports used only by type checkers."""
    return (isinstance(test, ast.Name) and test.id == "TYPE_CHECKING") or (
        isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING"
    )


def _collect(node: ast.AST, path: str, deferred: bool, out: List[ImportEdge]) -> None:
    """Walk the tree, remembering whether an import runs at module load."""
    for child in ast.iter_child_nodes(node):
        if isinstance(child, ast.Import):
            for alias in child.names:
                out.append(ImportEdge(path, alias.name, deferred=deferred))
        elif isinstance(child, ast.ImportFrom):
            out.append(
                ImportEdge(
                    path,
                    child.module or "",
                    names=[a.name for a in child.names if a.name != "*"],
                    level=child.level,
                    deferred=deferred,
                )
            )
        elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            _collect(child, path, True, out)
        elif isinstance(child, ast.If) and _is_type_checking(child.test):
            for stmt in child.body:
                _collect(ast.Module([stmt], []), path, True, out)
            for stmt in child.orelse:
                _collect(ast.Module([stmt], []), path, deferred, out)
        else:
            _collect(child, path, deferred, out)


def read_imports(path: str, tree: ast.AST) -> List[ImportEdge]:
    """The imports of a parsed file, sorted by target."""
    imports: List[ImportEdge] = []
    _collect(tree, path, False, imports)
    imports.sort(key=lambda e: e.target)
    return imports


def imports_regex(path: str, content: str) -> List[ImportEdge]:
    """Imports of a file that does not parse (syntax errors, Python 2), from its text."""
    imports: List[ImportEdge] = []
    for match in re.findall(r"^\s*import\s+([a-zA-Z0-9_\.]+)", content, re.MULTILINE):
        imports.append(ImportEdge(source=path, target=match))
    for dots, module in re.findall(
        r"^\s*from\s+(\.*)([a-zA-Z0-9_\.]*)\s+import", content, re.MULTILINE
    ):
        imports.append(ImportEdge(source=path, target=module, level=len(dots)))
    return imports
