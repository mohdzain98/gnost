"""Routes of Flask, FastAPI/Starlette and Django projects.

Decorators and urlpatterns are read from the syntax tree. Router prefixes are
resolved across files: `app.include_router(chat.router, prefix="/chat")`,
`app.register_blueprint(bp, url_prefix="/x")` and Django `include("app.urls")`.
Anything that is not a literal string is shown as `<dynamic>`.
"""

from __future__ import annotations

import ast
from typing import Dict, List, Optional, Set, Tuple

from gnost.core.resolver import ImportResolver
from gnost.facts.routes import (
    Ref,
    RouteFacts,
    read_routes,
)
from gnost.routes.models import Route, join_paths, resolve_prefixes


def extract(path: str, content: str) -> Optional[RouteFacts]:
    """Route facts of one file, or None when it cannot be parsed."""
    try:
        tree = ast.parse(content)
    except (SyntaxError, ValueError):
        return None
    return read_routes(path, tree)


# -------------------------
# Linking across files
# -------------------------


class _Linker:
    def __init__(self, facts: Dict[str, RouteFacts], resolver: ImportResolver):
        self.facts = facts
        self.resolver = resolver
        self.mounts_into: Dict[Tuple[str, str], List[Tuple[str, str, str]]] = {}
        for facts_ in facts.values():
            for mount in facts_.mounts:
                target = self._resolve_ref(facts_, mount.target)
                if target:
                    self.mounts_into.setdefault(target, []).append(
                        (facts_.path, mount.receiver, mount.prefix)
                    )

    def _module_file(
        self, source: str, module: str, level: int, name: Optional[str]
    ) -> Optional[str]:
        return self.resolver.module_file(source, module, level, name)

    def _resolve_ref(self, facts: RouteFacts, ref: Ref) -> Optional[Tuple[str, str]]:
        """(file, variable) a reference such as `chat.router` points at."""
        base, attr = ref
        if attr is None:
            if base in facts.framework_hint:
                return (facts.path, base)
            imported = facts.imports.get(base)
            if imported and imported[1]:
                module, name, level = imported
                target = self._module_file(facts.path, module, level, None)
                if target:
                    return (target, name)
            return None
        imported = facts.imports.get(base)
        if imported:
            module, name, level = imported
            target = self._module_file(facts.path, module, level, name)
            if target:
                return (target, attr)
        return None

    def prefixes(self, file: str, var: str) -> List[str]:
        """Every URL prefix `var` ends up under, outermost first."""
        return resolve_prefixes(
            (file, var),
            own=lambda k: (
                self.facts[k[0]].own_prefix.get(k[1], "") if k[0] in self.facts else ""
            ),
            parents=lambda k: [
                ((f, v), prefix) for f, v, prefix in self.mounts_into.get(k, [])
            ],
        )


def link(facts: Dict[str, RouteFacts], resolver: ImportResolver) -> List[Route]:
    linker = _Linker(facts, resolver)
    routes: List[Route] = []

    for path, file_facts in sorted(facts.items()):
        for decl in file_facts.decls + file_facts.registered:
            owner_file, owner_var = path, decl.receiver
            framework = file_facts.framework_hint.get(decl.receiver)
            if framework is None:  # a router imported from another module
                target = linker._resolve_ref(file_facts, (decl.receiver, None))
                if target and target[0] in facts:
                    owner_file, owner_var = target
                    framework = facts[owner_file].framework_hint.get(owner_var)
            if framework is None:
                continue  # `@something.get(...)` on an unknown object: not a router
            for prefix in linker.prefixes(owner_file, owner_var):
                full = join_paths(prefix, decl.path)
                for method in decl.methods:
                    routes.append(
                        Route(method, full, decl.handler, path, decl.line, framework)
                    )

    routes += _django_routes(facts, linker)
    unique = {(r.method, r.path, r.handler, r.file, r.line): r for r in routes}
    return sorted(unique.values(), key=lambda r: (r.path, r.method, r.file, r.line))


# -------------------------
# Django urlconfs
# -------------------------


def _django_routes(facts: Dict[str, RouteFacts], linker: _Linker) -> List[Route]:
    """Flatten urlpatterns, following include() from the urlconfs nobody includes."""
    urlconfs = {p: f for p, f in facts.items() if f.urlpatterns}
    if not urlconfs:
        return []

    included: Set[str] = set()
    targets: Dict[Tuple[str, int], str] = {}
    for path, f in urlconfs.items():
        for entry in f.urlpatterns:
            if entry.include:
                target = linker._module_file(path, entry.include, 0, None)
                if target in urlconfs:
                    targets[(path, entry.line)] = target
                    included.add(target)

    routes: List[Route] = []

    def walk(path: str, prefix: str, trail: Tuple[str, ...]) -> None:
        f = urlconfs[path]
        for entry in f.urlpatterns:
            pattern = _clean_pattern(entry.pattern)
            if entry.include and (path, entry.line) in targets:
                target = targets[(path, entry.line)]
                if target not in trail:
                    walk(target, join_paths(prefix, pattern), trail + (path,))
            elif entry.include_router and entry.include_router in f.framework_hint:
                for reg in f.registered:
                    if reg.receiver == entry.include_router:
                        routes.append(
                            Route(
                                "ANY",
                                join_paths(prefix, pattern, reg.path),
                                reg.handler,
                                path,
                                reg.line,
                                "Django",
                            )
                        )
            elif entry.view:
                routes.append(
                    Route(
                        "ANY",
                        join_paths(prefix, pattern),
                        entry.view,
                        path,
                        entry.line,
                        "Django",
                    )
                )

    roots = sorted(set(urlconfs) - included) or sorted(urlconfs)
    for root in roots:
        walk(root, "", ())
    return routes


def _clean_pattern(pattern: str) -> str:
    """Drop regex anchors from `re_path` patterns: ^api/users/$ -> api/users/."""
    return pattern.lstrip("^").rstrip("$")
