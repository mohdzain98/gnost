"""Function-level call graph for Python projects.

The file graph says which files depend on which; this one says which *functions*
call which, so a request can be followed from its handler down through the code.

Calls are resolved through the syntax tree and the project's imports:

    helper()                a function or class in the same file
    helper()                a name imported with `from x import helper`
    store.save()            a module imported as `store`
    Store.load()            a class (local or imported)
    self.step()             a method of the same class (or a base class in the file)

Calls through other objects (`self.client.send()`, `request.json()`) are not
followed: without types there is no way to know what they point at.
"""

from __future__ import annotations

import ast
import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

from gnost.core.resolver import ImportResolver
from gnost.facts.symbols import (
    MAIN,
    MODULE,  # noqa: F401  (re-exported: callers and tests import it from here)
    CallRef,
    FileSymbols,
    FuncInfo,
    read_symbols,
)
from gnost.scanner.models import ScanResult

Node = Tuple[str, str]  # (file, qualified name)
TASK_DISPATCH = {"delay", "apply_async", "s", "si", "signature", "apply"}


@dataclass
class CallGraph:
    functions: Dict[Node, FuncInfo] = field(default_factory=dict)
    edges: Dict[Node, List[Node]] = field(default_factory=dict)  # in call order
    unparsed: List[str] = field(default_factory=list)

    def calls_of(self, node: Node) -> List[Node]:
        return self.edges.get(node, [])

    @property
    def edge_count(self) -> int:
        return sum(len(v) for v in self.edges.values())


# -------------------------
# Reading one file
# -------------------------


def read_file(path: str, content: str) -> Optional[FileSymbols]:
    """Symbols of one file's text, or None when it cannot be parsed."""
    try:
        tree = ast.parse(content)
    except (SyntaxError, ValueError):
        return None
    return read_symbols(path, tree)


# -------------------------
# Resolving calls
# -------------------------


class _Resolver:
    def __init__(self, files: Dict[str, FileSymbols], imports: ImportResolver):
        self.files = files
        self.imports = imports

    def target(self, symbols: FileSymbols, owner: str, ref: CallRef) -> Optional[Node]:
        if ref.kind == "self":
            cls = owner.split(".")[0] if "." in owner else None
            return self._method(symbols, cls, ref.name) if cls else None
        if ref.kind == "name":
            return self._named(symbols, ref.name)
        return self._attribute(symbols, ref.base or "", ref.name)

    def _method(
        self,
        symbols: FileSymbols,
        cls: Optional[str],
        name: str,
        seen: Optional[Set[str]] = None,
    ) -> Optional[Node]:
        seen = seen or set()
        if cls is None or cls in seen:
            return None
        qual = f"{cls}.{name}"
        if qual in symbols.functions:
            return (symbols.path, qual)
        for base in symbols.classes.get(cls, []):
            found = self._method(symbols, base, name, seen | {cls})
            if found:
                return found
        return None

    def _symbol(self, symbols: FileSymbols, name: str) -> Optional[Node]:
        """A function, or a class (its __init__), defined in `symbols`."""
        if name in symbols.functions:
            return (symbols.path, name)
        if name in symbols.classes:
            init = self._method(symbols, name, "__init__")
            return init
        return None

    def _named(self, symbols: FileSymbols, name: str) -> Optional[Node]:
        local = self._symbol(symbols, name)
        if local:
            return local
        imported = symbols.imports.get(name)
        if not imported or not imported[1]:
            return None
        module, attr, level = imported
        file = self.imports.module_file(symbols.path, module, level, None)
        target = self.files.get(file) if file else None
        return self._symbol(target, attr) if target and attr else None

    def _attribute(self, symbols: FileSymbols, base: str, name: str) -> Optional[Node]:
        # task.delay(...) / task.apply_async(...): dispatching a Celery-style task
        # runs the task function itself.
        if name in TASK_DISPATCH:
            task = self._named(symbols, base)
            if task:
                return task

        # Class.method() on a class defined here
        if base in symbols.classes:
            return self._method(symbols, base, name)

        imported = symbols.imports.get(base)
        if not imported:
            return None
        module, attr, level = imported

        # `from pkg.mod import Class` then Class.method()
        if attr is not None:
            owner_file = self.imports.module_file(symbols.path, module, level, None)
            owner = self.files.get(owner_file) if owner_file else None
            if owner and attr in owner.classes:
                return self._method(owner, attr, name)

        # `import pkg.mod as base`, or `from pkg import base` where base is a module
        file = self.imports.module_file(symbols.path, module, level, attr)
        target = self.files.get(file) if file else None
        return self._symbol(target, name) if target else None


def build_call_graph(scan: ScanResult, resolver: ImportResolver) -> CallGraph:
    graph = CallGraph()
    files: Dict[str, FileSymbols] = {}

    store = scan.facts_store()
    for info in scan.files:
        if info.language != "python":
            continue
        facts = store.get(info.path)
        if facts is None:
            continue
        if facts.symbols is None:
            graph.unparsed.append(info.path)
        else:
            files[info.path] = facts.symbols

    linker = _Resolver(files, resolver)
    for path, symbols in sorted(files.items()):
        for qual, func in symbols.functions.items():
            node = (path, qual)
            graph.functions[node] = func
            targets: List[Node] = []
            for ref in func.calls:
                target = linker.target(symbols, qual, ref)
                if target and target != node and target not in targets:
                    targets.append(target)
            if targets:
                graph.edges[node] = targets

    graph.unparsed.sort()
    return graph


# -------------------------
# Flows: the call tree below an entry point
# -------------------------

MAX_FLOWS = 25  # entries kept in the output
TREE_DEPTH = 5  # levels of calls followed
TREE_NODES = 60  # most functions listed under one entry


@dataclass
class CallNode:
    function: str
    file: str
    line: int
    calls: List["CallNode"] = field(default_factory=list)
    repeat: bool = False  # already shown earlier in this tree


@dataclass
class FunctionFlow:
    kind: str  # "route" or "main"
    label: str  # "POST /v1/ingest" or "app/main.py"
    entry: CallNode
    size: int  # functions in the tree, entry included
    truncated: bool = False  # depth or size limit cut the tree short


def build_tree(
    graph: CallGraph, start: Node, depth: int = TREE_DEPTH, limit: int = TREE_NODES
) -> Tuple[CallNode, int, bool]:
    """Call tree below `start`: (root, number of functions, was it cut short)."""
    seen: Set[Node] = {start}
    count = 1
    cut = False

    def make(node: Node, remaining: int) -> CallNode:
        nonlocal count, cut
        info = graph.functions.get(node)
        result = CallNode(node[1], node[0], info.line if info else 0)
        if remaining == 0:
            cut = cut or bool(graph.calls_of(node))
            return result
        for child in graph.calls_of(node):
            if child in seen:
                again = graph.functions.get(child)
                result.calls.append(
                    CallNode(
                        child[1], child[0], again.line if again else 0, repeat=True
                    )
                )
                continue
            if count >= limit:
                cut = True
                break
            seen.add(child)
            count += 1
            result.calls.append(make(child, remaining - 1))
        return result

    return make(start, depth), count, cut


def find_flows(
    scan: ScanResult,
    graph: CallGraph,
    depth: int = TREE_DEPTH,
    limit: int = MAX_FLOWS,
) -> List[FunctionFlow]:
    """Flows for the program's main entry points and its routes.

    Entries that call nothing the graph can resolve are left out. Main entries
    come first, then routes with the biggest call trees.
    """
    flows: List[FunctionFlow] = []

    for ep in scan.entry_points:
        node = (ep.file, MAIN)
        if (
            ep.priority == ep.PRIMARY
            and node in graph.functions
            and graph.calls_of(node)
        ):
            tree, size, cut = build_tree(graph, node, depth)
            label = os.path.relpath(ep.file, scan.root).replace(os.sep, "/")
            flows.append(FunctionFlow("main", label, tree, size, cut))

    routed: List[FunctionFlow] = []
    done: Set[Tuple[str, str]] = set()
    for route in scan.routes:
        name = route.handler.split(".")[-1]
        node = (
            route.file,
            route.handler if route.handler in {q for (_, q) in ()} else name,
        )
        node = (route.file, name)
        if node not in graph.functions or not graph.calls_of(node):
            continue
        key = (f"{route.method} {route.path}", name)
        if key in done:
            continue
        done.add(key)
        tree, size, cut = build_tree(graph, node, depth)
        routed.append(
            FunctionFlow("route", f"{route.method} {route.path}", tree, size, cut)
        )

    routed.sort(key=lambda f: (-f.size, f.label))
    return (flows + routed)[:limit]
