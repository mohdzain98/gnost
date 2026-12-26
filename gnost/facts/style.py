"""Style counts of one parsed Python file: how it names, documents, types and structures code.

Every measurement is a count per choice (`naming.function`: snake 12, camel 1), so counts from
many files and repositories merge by adding. Only counts are kept, never source text.
"""

from __future__ import annotations

import ast
import re
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

LENGTH_CAP = 200  # longer functions share one bucket
FILE_BUCKET = 50  # file lengths are counted in steps of this many lines
LOG_OBJECTS = {"logging", "logger", "log", "_log", "LOG", "LOGGER"}
LOG_METHODS = {"debug", "info", "warning", "warn", "error", "exception", "critical"}
TYPING_GENERICS = {"List", "Dict", "Tuple", "Set", "FrozenSet", "Type"}
BUILTIN_GENERICS = {"list", "dict", "tuple", "set", "frozenset", "type"}
LIBRARIES = {  # family: the libraries that do that job
    "http": {"requests", "httpx", "aiohttp"},
    "models": {"pydantic", "attrs", "marshmallow"},
    "cli": {"click", "typer", "argparse"},
    "dataframes": {"pandas", "polars"},
    "orm": {"sqlalchemy", "django", "peewee"},
}
SNAKE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)+$")
CAMEL = re.compile(r"^[a-z]+([A-Z][a-z0-9]*)+$")
PASCAL = re.compile(r"^[A-Z][a-zA-Z0-9]*$")
UPPER = re.compile(r"^[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$")


@dataclass(frozen=True)
class StyleCounts:
    """Counts per option, grouped by the question they answer (`typehints.optional`)."""

    groups: Mapping[str, Mapping[str, int]]

    def to_dict(self) -> dict[str, dict[str, int]]:
        """The JSON form, sorted so the same counts give the same text."""
        return {g: dict(sorted(o.items())) for g, o in sorted(self.groups.items())}


def merge_counts(parts: Iterable[StyleCounts]) -> StyleCounts:
    """The sum of many counts."""
    total: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for part in parts:
        for group, options in part.groups.items():
            for option, count in options.items():
                total[group][option] += count
    return StyleCounts({g: dict(o) for g, o in total.items()})


def read_style(tree: ast.AST, loc: int) -> StyleCounts:
    """The style counts of a parsed file; `loc` is its number of code lines."""
    reader = _StyleReader()
    reader.visit(tree)
    reader.count("file.lines", str(loc // FILE_BUCKET * FILE_BUCKET))
    if isinstance(tree, ast.Module):
        reader.read_module(tree)
    return StyleCounts({g: dict(o) for g, o in reader.groups.items()})


class _StyleReader(ast.NodeVisitor):
    """Walks a tree once and tallies every group."""

    def __init__(self) -> None:
        self.groups: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self._handlers = 0  # depth of except blocks we are inside

    def count(self, group: str, option: str) -> None:
        """Add one to an option of a group."""
        self.groups[group][option] += 1

    # ------------------------------------------------------------- module

    def read_module(self, module: ast.Module) -> None:
        """Module-level facts: docstring, constants, top-level shape, imports and tests."""
        self._docstring(module, public=True)
        for node in module.body:
            if isinstance(node, ast.ClassDef):
                self.count("structure.top_level", "class")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.count("structure.top_level", "function")
            elif isinstance(node, ast.Assign):
                self._constants(node)
        future = any(
            isinstance(n, ast.ImportFrom) and n.module == "__future__"
            for n in module.body
        )
        self.count("imports.future_annotations", "present" if future else "absent")

    def _constants(self, node: ast.Assign) -> None:
        if not isinstance(node.value, (ast.Constant, ast.Tuple, ast.Dict, ast.List)):
            return
        for target in node.targets:
            if isinstance(target, ast.Name) and not target.id.startswith("__"):
                name = target.id.lstrip("_")
                self.count("naming.constant", "upper" if UPPER.match(name) else "lower")

    # ---------------------------------------------------------- definitions

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        """Count a function's name, docstring, types and size, then its body."""
        self._function(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        """An async function is read like a plain one."""
        self._function(node)
        self.generic_visit(node)

    def _function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        name = node.name
        if not (name.startswith("__") and name.endswith("__")):
            self._case("naming.function", name.lstrip("_"))
            self._docstring(node, public=not name.startswith("_"))
        for decorator in node.decorator_list:
            marker = _base_name(decorator)
            if marker in ("fixture", "parametrize"):
                self.count("tests.markers", marker)
        params = [*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs]
        params = [p for p in params if p.arg not in ("self", "cls")]
        extra = [a for a in (node.args.vararg, node.args.kwarg) if a is not None]
        for arg in (*params, *extra):
            self.count("typehints.params", "annotated" if arg.annotation else "bare")
            self._annotation(arg.annotation)
        self.count("typehints.returns", "annotated" if node.returns else "bare")
        self._annotation(node.returns)
        self.count("function.params", str(min(len(params), LENGTH_CAP)))
        self.count("function.lines", str(min(_length(node), LENGTH_CAP)))

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Count a class's name, docstring and whether it defines an exception."""
        if PASCAL.match(node.name):
            self.count("naming.class", "pascal")
        elif node.name.islower() or "_" in node.name:
            self.count("naming.class", "other")
        self._docstring(node, public=not node.name.startswith("_"))
        if any(_base_name(b).endswith(("Error", "Exception")) for b in node.bases):
            self.count("errors.exception_classes", "defined")
        self.generic_visit(node)

    def _case(self, group: str, name: str) -> None:
        """Count a name when its case is unambiguous (a lone lowercase word is not)."""
        if SNAKE.match(name):
            self.count(group, "snake")
        elif CAMEL.match(name):
            self.count(group, "camel")

    def _docstring(self, node: ast.AST, public: bool) -> None:
        text = ast.get_docstring(node, clean=False)  # type: ignore[arg-type]
        if public:
            self.count("docstring.coverage", "present" if text else "missing")
        if text:
            self.count("docstring.style", _docstring_style(text))

    def _annotation(self, node: ast.AST | None) -> None:
        if node is None:
            return
        for part in ast.walk(node):
            if isinstance(part, ast.BinOp) and isinstance(part.op, ast.BitOr):
                if _is_none(part.left) or _is_none(part.right):
                    self.count("typehints.optional", "x_or_none")
            elif isinstance(part, ast.Subscript):
                self._subscript(part)

    def _subscript(self, node: ast.Subscript) -> None:
        name = _base_name(node.value)
        if name == "Optional":
            self.count("typehints.optional", "Optional")
        elif name in TYPING_GENERICS:
            self.count("typehints.generics", "typing")
        elif name in BUILTIN_GENERICS:
            self.count("typehints.generics", "builtin")

    # ------------------------------------------------------------ statements

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        """Count how the handler catches, and track that we are inside one."""
        if node.type is None:
            self.count("errors.except", "bare")
        elif _base_name(node.type) in ("Exception", "BaseException"):
            self.count("errors.except", "broad")
        else:
            self.count("errors.except", "specific")
        self._handlers += 1
        self.generic_visit(node)
        self._handlers -= 1

    def visit_Raise(self, node: ast.Raise) -> None:
        """Inside a handler, count whether a new error says what caused it."""
        if self._handlers and node.exc is not None:
            self.count("errors.raise_in_handler", "from" if node.cause else "plain")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        """Count print against logging calls, and `.format` strings."""
        func = node.func
        if isinstance(func, ast.Name) and func.id == "print":
            self.count("output.channel", "print")
        elif isinstance(func, ast.Attribute):
            owner = func.value
            if (
                isinstance(owner, ast.Name)
                and owner.id in LOG_OBJECTS
                and func.attr in LOG_METHODS
            ):
                self.count("output.channel", "logging")
            elif func.attr == "format" and _is_text(owner):
                self.count("strings.format", "format")
        self.generic_visit(node)

    def visit_JoinedStr(self, node: ast.JoinedStr) -> None:
        """An f-string."""
        self.count("strings.format", "fstring")
        self.generic_visit(node)

    def visit_BinOp(self, node: ast.BinOp) -> None:
        """A `%` format string."""
        if isinstance(node.op, ast.Mod) and _is_text(node.left):
            self.count("strings.format", "percent")
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        """Variable annotations use the same optional and generic styles."""
        self._annotation(node.annotation)
        self.generic_visit(node)

    def visit_Import(self, node: ast.Import) -> None:
        """`import x`: the library family and the test framework."""
        self.count("imports.form", "import")
        for alias in node.names:
            self._library(alias.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        """`from x import y`: absolute or relative."""
        self.count("imports.form", "relative" if node.level else "from")
        if node.module and not node.level:
            self._library(node.module)
        self.generic_visit(node)

    def _library(self, module: str) -> None:
        root = module.split(".")[0]
        if root in ("pytest", "unittest"):
            self.count("tests.framework", root)
        for family, names in LIBRARIES.items():
            if root in names:
                self.count(f"libs.{family}", root)


def _length(node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    return (node.end_lineno or node.lineno) - node.lineno + 1


def _base_name(node: ast.AST) -> str:
    """The last name of `a.b.C` or `C` (empty for other expressions)."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Call):
        return _base_name(node.func)
    return ""


def _is_none(node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and node.value is None


def _is_text(node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


def _docstring_style(text: str) -> str:
    """Google, NumPy, reST, or plain prose."""
    if re.search(r"^\s*(Args|Arguments|Returns|Raises|Yields):\s*$", text, re.M):
        return "google"
    if re.search(r"^\s*(Parameters|Returns|Raises)\s*\n\s*-{3,}", text, re.M):
        return "numpy"
    if re.search(r"^\s*:(param|returns?|raises?|type)\b", text, re.M):
        return "rest"
    return "plain"
