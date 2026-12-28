"""Per-file symbols for the call graph: functions, classes, imports and the calls each makes.

Read from a syntax tree the facts extractor has already parsed. Resolving the calls across
files into a graph stays in `gnost.core.callgraph`.
"""

from __future__ import annotations

import ast
from collections.abc import Iterable
from dataclasses import dataclass, field

MODULE = "<module>"  # code that runs when the file is imported
MAIN = "<main>"  # the body of `if __name__ == "__main__":`


@dataclass
class CallRef:
    """A call site: how it is written (name, attr, self), its base and line."""

    kind: str  # "name", "attr" or "self"
    base: str | None
    name: str
    line: int


@dataclass
class FuncInfo:
    """A function or method with the calls it makes."""

    file: str
    qualname: str
    line: int
    calls: list[CallRef] = field(default_factory=list)


@dataclass
class FileSymbols:
    """The functions, classes and imports of one file, for the call graph."""

    path: str
    functions: dict[str, FuncInfo] = field(default_factory=dict)
    classes: dict[str, list[str]] = field(default_factory=dict)  # class -> base names
    imports: dict[str, tuple[str, str | None, int]] = field(default_factory=dict)


# -------------------------
# Reading one file
# -------------------------


def _call_ref(call: ast.Call) -> CallRef | None:
    """The call as a `CallRef`, or None for calls the graph cannot follow."""
    func = call.func
    if isinstance(func, ast.Name):
        return CallRef("name", None, func.id, call.lineno)
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        base = func.value.id
        kind = "self" if base in ("self", "cls") else "attr"
        return CallRef(kind, base, func.attr, call.lineno)
    return None


def _calls_in(nodes: Iterable[ast.AST]) -> list[CallRef]:
    """The call sites under the nodes, in the order they are written."""
    found: list[tuple[tuple[int, int], CallRef]] = []
    for top in nodes:
        for node in ast.walk(top):
            if isinstance(node, ast.Call):
                ref = _call_ref(node)
                if ref:
                    found.append(((node.lineno, node.col_offset), ref))
    found.sort(key=lambda item: item[0])  # no two listed calls start at one place
    return [ref for _, ref in found]


def _is_main_guard(node: ast.AST) -> bool:
    """True for `if __name__ == "__main__":`."""
    if not isinstance(node, ast.If):
        return False
    test = node.test
    if not (
        isinstance(test, ast.Compare)
        and len(test.ops) == 1
        and isinstance(test.ops[0], ast.Eq)
    ):
        return False
    sides = [test.left, test.comparators[0]]
    return any(isinstance(s, ast.Name) and s.id == "__name__" for s in sides) and any(
        isinstance(s, ast.Constant) and s.value == "__main__" for s in sides
    )


def read_symbols(path: str, tree: ast.AST) -> FileSymbols:
    """The functions, classes and imports of one parsed file, with the calls each function makes."""
    symbols = FileSymbols(path=path)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                local = alias.asname or alias.name.split(".")[0]
                module = alias.name if alias.asname else alias.name.split(".")[0]
                symbols.imports[local] = (module, None, 0)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                symbols.imports[alias.asname or alias.name] = (
                    node.module or "",
                    alias.name,
                    node.level,
                )

    module_level: list[ast.AST] = []
    main_level: list[ast.AST] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            symbols.functions[node.name] = FuncInfo(
                path, node.name, node.lineno, _calls_in(node.body)
            )
        elif isinstance(node, ast.ClassDef):
            symbols.classes[node.name] = [
                b.id for b in node.bases if isinstance(b, ast.Name)
            ]
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    qual = f"{node.name}.{item.name}"
                    symbols.functions[qual] = FuncInfo(
                        path, qual, item.lineno, _calls_in(item.body)
                    )
        elif _is_main_guard(node):
            main_level += node.body  # type: ignore[attr-defined]
        elif not isinstance(node, (ast.Import, ast.ImportFrom)):
            module_level.append(node)

    if main_level:
        symbols.functions[MAIN] = FuncInfo(
            path, MAIN, main_level[0].lineno, _calls_in(main_level)
        )
    module_calls = _calls_in(module_level)
    if module_calls:
        symbols.functions[MODULE] = FuncInfo(path, MODULE, 1, module_calls)
    return symbols
