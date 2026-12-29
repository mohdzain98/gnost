"""Route facts of one Python file: decorators, router mounts and Django `urlpatterns`.

Read by the Rust core. Linking the facts of all files into routes (prefixes, `include`)
stays in `gnost.routes.python`. Anything that is not a literal string is recorded as `<dynamic>`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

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
