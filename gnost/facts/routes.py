"""Route facts of one Python file: decorators, router mounts and Django `urlpatterns`.

Read from the syntax tree of a file the facts extractor has already parsed. Linking the
facts of all files into routes (prefixes, `include`) stays in `gnost.routes.python`.
Anything that is not a literal string is recorded as `<dynamic>`.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from typing import Optional

HTTP_METHODS = {"get", "post", "put", "delete", "patch", "options", "head", "trace"}
ROUTER_FACTORIES = {
    "FastAPI": "FastAPI",
    "APIRouter": "FastAPI",
    "Flask": "Flask",
    "Blueprint": "Flask",
    "Router": "FastAPI",
    "DefaultRouter": "Django",
    "SimpleRouter": "Django",
}
PREFIX_KEYWORDS = ("prefix", "url_prefix")

Ref = tuple[str, Optional[str]]  # ("chat", "router") for chat.router, ("router", None)


@dataclass
class RouteDecl:
    """A route declared by a decorator, such as `@app.get("/x")`."""

    receiver: str
    methods: list[str]
    path: str
    handler: str
    line: int


@dataclass
class Mount:
    """A router mounted on another one under a prefix."""

    receiver: str
    target: Ref
    prefix: str


@dataclass
class UrlEntry:
    """One entry of a Django `urlpatterns` list."""

    pattern: str
    view: str  # handler text, or "" for includes
    include: str | None  # dotted module of include("pkg.urls")
    include_router: str | None  # router variable of include(router.urls)
    line: int


@dataclass
class RouteFacts:
    """Everything one file says about routes: declarations, mounts, URL entries."""

    path: str
    framework_hint: dict[str, str] = field(
        default_factory=dict
    )  # receiver -> framework
    own_prefix: dict[str, str] = field(default_factory=dict)  # receiver -> prefix
    imports: dict[str, tuple[str, str | None, int]] = field(default_factory=dict)
    decls: list[RouteDecl] = field(default_factory=list)
    mounts: list[Mount] = field(default_factory=list)
    urlpatterns: list[UrlEntry] = field(default_factory=list)
    registered: list[RouteDecl] = field(default_factory=list)  # DRF router.register


def _const_str(node: ast.AST | None) -> str | None:
    """The node's text when it is a string literal."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _kw(call: ast.Call, *names: str) -> ast.AST | None:
    """The value of the first keyword argument with one of the names."""
    for kw in call.keywords:
        if kw.arg in names:
            return kw.value
    return None


def _call_name(call: ast.Call) -> str:
    """The last name of the callee (`foo` for `a.foo()`); empty for other forms."""
    func = call.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def _ref(node: ast.AST) -> Ref | None:
    """A `name` or `name.attr` expression as a `Ref`."""
    if isinstance(node, ast.Name):
        return (node.id, None)
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return (node.value.id, node.attr)
    return None


def _string_list(node: ast.AST | None) -> list[str]:
    """The string literals of a list, tuple or set node."""
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return [s for s in (_const_str(e) for e in node.elts) if s]
    single = _const_str(node)
    return [single] if single else []


def read_routes(path: str, tree: ast.AST) -> RouteFacts:
    """The route facts of one parsed file."""
    facts = RouteFacts(path=path)
    where: dict[int, tuple[int, int]] = {}  # call position by fact
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                local = alias.asname or alias.name.split(".")[0]
                module = alias.name if alias.asname else alias.name.split(".")[0]
                facts.imports[local] = (module, None, 0)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                facts.imports[alias.asname or alias.name] = (
                    node.module or "",
                    alias.name,
                    node.level,
                )
        elif isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            _read_router_assignment(facts, node)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            _read_decorators(facts, node)
        elif isinstance(node, ast.Call):
            _read_call(facts, node, where)

    for node in ast.walk(tree):  # urlpatterns = [...] holds a list, not a call
        if (
            isinstance(node, ast.Assign)
            and isinstance(node.value, (ast.List, ast.Tuple))
            and any(
                isinstance(t, ast.Name) and t.id == "urlpatterns" for t in node.targets
            )
        ):
            facts.urlpatterns += _url_entries(node.value)
        elif (
            isinstance(node, ast.AugAssign)
            and isinstance(node.target, ast.Name)
            and node.target.id == "urlpatterns"
            and isinstance(node.value, (ast.List, ast.Tuple))
        ):
            facts.urlpatterns += _url_entries(node.value)

    facts.urlpatterns.sort(key=lambda e: e.line)
    # calls are listed in the order they are written, not in tree-walk order
    facts.mounts.sort(key=lambda m: where[id(m)])
    facts.registered.sort(key=lambda r: where[id(r)])
    return facts


def _read_router_assignment(facts: RouteFacts, node: ast.Assign) -> None:
    """Record `router = APIRouter(prefix=...)` style assignments in `facts`."""
    name = _call_name(node.value)  # type: ignore[arg-type]
    framework = ROUTER_FACTORIES.get(name)
    if not framework:
        return
    for target in node.targets:
        if isinstance(target, ast.Name):
            facts.framework_hint[target.id] = framework
            prefix = _const_str(_kw(node.value, *PREFIX_KEYWORDS))  # type: ignore[arg-type]
            if prefix:
                facts.own_prefix[target.id] = prefix


def _read_decorators(facts: RouteFacts, func: ast.AST) -> None:
    """Record the route decorators of a function in `facts`."""
    assert isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef))
    for dec in func.decorator_list:
        if not (
            isinstance(dec, ast.Call)
            and isinstance(dec.func, ast.Attribute)
            and isinstance(dec.func.value, ast.Name)
        ):
            continue
        receiver, attr = dec.func.value.id, dec.func.attr
        first = dec.args[0] if dec.args else _kw(dec, "path", "rule")
        path = _const_str(first)
        if attr in HTTP_METHODS:
            methods = [attr.upper()]
        elif attr in ("route", "api_route"):
            listed = _string_list(_kw(dec, "methods"))
            methods = [m.upper() for m in listed] or ["GET"]
        elif attr == "websocket":
            methods = ["WS"]
        else:
            continue
        facts.decls.append(
            RouteDecl(
                receiver,
                methods,
                path if path is not None else "<dynamic>",
                func.name,
                func.lineno,
            )
        )


def _read_call(
    facts: RouteFacts, call: ast.Call, where: dict[int, tuple[int, int]]
) -> None:
    """Record mount and register calls such as `include_router` in `facts`."""
    if not (
        isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name)
    ):
        return
    receiver, attr = call.func.value.id, call.func.attr

    if attr in ("include_router", "register_blueprint") and call.args:
        target = _ref(call.args[0])
        if target:
            prefix = _const_str(_kw(call, *PREFIX_KEYWORDS)) or ""
            mount = Mount(receiver, target, prefix)
            facts.mounts.append(mount)
            where[id(mount)] = (call.lineno, call.col_offset)
    elif (
        attr == "register" and len(call.args) >= 2
    ):  # DRF: router.register("users", UserViewSet)
        prefix = _const_str(call.args[0])
        view = _ref(call.args[1])
        if prefix is not None and view:
            decl = RouteDecl(receiver, ["ANY"], prefix, view[1] or view[0], call.lineno)
            facts.registered.append(decl)
            where[id(decl)] = (call.lineno, call.col_offset)


def _url_entries(container: ast.AST) -> list[UrlEntry]:
    """The `path()` and `include()` entries of a urlpatterns list."""
    entries: list[UrlEntry] = []
    for item in getattr(container, "elts", []):
        if not (
            isinstance(item, ast.Call)
            and _call_name(item) in ("path", "re_path", "url")
        ):
            continue
        if len(item.args) < 2:
            continue
        pattern = _const_str(item.args[0])
        target = item.args[1]
        include: str | None = None
        include_router: str | None = None
        view = ""
        if (
            isinstance(target, ast.Call)
            and _call_name(target) == "include"
            and target.args
        ):
            arg = target.args[0]
            include = _const_str(arg)
            if (
                isinstance(arg, ast.Attribute)
                and arg.attr == "urls"
                and isinstance(arg.value, ast.Name)
            ):
                include_router = arg.value.id
        elif isinstance(target, ast.Call):
            view = _expr_text(target.func)  # Foo.as_view()
        else:
            view = _expr_text(target)
        entries.append(
            UrlEntry(
                pattern if pattern is not None else "<dynamic>",
                view,
                include,
                include_router,
                item.lineno,
            )
        )
    return entries


def _expr_text(node: ast.AST) -> str:
    """A dotted name for names, attributes and calls; `<dynamic>` otherwise."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _expr_text(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    if isinstance(node, ast.Call):
        return _expr_text(node.func)
    return "<dynamic>"
