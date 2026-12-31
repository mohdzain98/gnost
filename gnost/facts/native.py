"""The bridge to the Rust core (`gnost._core`): many files read at once, as plain facts.

The core is the only reader of Python, JavaScript, TypeScript, Java and Go files. A file it
could not parse comes back flagged `has_error`, with the facts it can still read from the text.
"""

from __future__ import annotations

import os
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from typing import Any

from gnost.facts.imports import FrameworkSignals
from gnost.facts.measures import PythonMeasures
from gnost.facts.routes import Mount, RouteDecl, RouteFacts, UrlEntry
from gnost.facts.style import StyleCounts
from gnost.facts.symbols import CallRef, FileSymbols, FuncInfo
from gnost.languages.base import ImportEdge

CONTRACT = 10  # must equal CONTRACT in gnost_core/src/lib.rs
READ_CHUNK = (
    512  # files per call to the core; its raw results are freed after each chunk
)
CHUNK_ENV = "GNOST_READ_CHUNK"  # 0 reads every file in one call


@dataclass(frozen=True)
class NativeFacts:
    """What the core read from one file; `has_error` means it did not parse."""

    has_error: bool
    loc: int
    generated: bool
    estimated_complexity: float
    imports: tuple[ImportEdge, ...]
    entry_reasons: tuple[str, ...]
    signals: FrameworkSignals | None = None
    symbols: FileSymbols | None = None
    routes: RouteFacts | None = None
    measures: PythonMeasures | None = None
    style: StyleCounts | None = None


class CoreMissingError(RuntimeError):
    """The Rust core is not installed, or is not the version this GNOST expects."""


def load_core() -> Any:
    """The `gnost._core` module; raises `CoreMissingError` when it is missing or of another contract."""
    try:
        from gnost import _core
    except ImportError as error:
        raise CoreMissingError(
            "the Rust core (gnost._core) is not installed: install GNOST from a wheel "
            "(pip install gnost) or build it with `make install`"
        ) from error
    if getattr(_core, "CONTRACT", None) != CONTRACT:
        raise CoreMissingError(
            f"the Rust core has contract {getattr(_core, 'CONTRACT', None)}, "
            f"this GNOST needs {CONTRACT}: reinstall GNOST or rebuild the core"
        )
    return _core


def chunks(paths: Sequence[str]) -> Iterator[list[str]]:
    """The paths in groups of `READ_CHUNK` (or `GNOST_READ_CHUNK`), so the core's output stays small.

    Only Python files use it: it cuts their peak memory, while for JS, TS and Java it only costs time.
    """
    try:
        size = int(os.environ.get(CHUNK_ENV, READ_CHUNK))
    except ValueError:
        size = READ_CHUNK
    size = size if size > 0 else max(len(paths), 1)
    for start in range(0, len(paths), size):
        yield list(paths[start : start + size])


def _symbols(path: str, raw: Any) -> FileSymbols:
    """The call-graph symbols of one file from the core's plain values."""
    return FileSymbols(
        path=path,
        functions={
            name: FuncInfo(path, name, line, [CallRef(*call) for call in calls])
            for name, line, calls in raw.functions
        },
        classes={name: list(bases) for name, bases in raw.classes},
        imports={
            local: (module, name, level) for local, module, name, level in raw.imports
        },
    )


def _routes(path: str, raw: Any, imports: Any) -> RouteFacts:
    """The route facts of one file; its imports are the ones the symbols hold."""
    return RouteFacts(
        path=path,
        framework_hint=dict(raw.framework_hint),
        own_prefix=dict(raw.own_prefix),
        imports={
            local: (module, name, level) for local, module, name, level in imports
        },
        decls=[RouteDecl(r, list(m), p, h, n) for r, m, p, h, n in raw.decls],
        mounts=[Mount(r, tuple(t), p) for r, t, p in raw.mounts],
        urlpatterns=[UrlEntry(*entry) for entry in raw.urlpatterns],
        registered=[RouteDecl(r, list(m), p, h, n) for r, m, p, h, n in raw.registered],
    )


def _native(raw: Any) -> NativeFacts:
    """The facts of one file from the core's plain values."""
    signals = None
    if raw.imported is not None:
        signals = FrameworkSignals(frozenset(raw.imported), frozenset(raw.called))
    return NativeFacts(
        has_error=raw.has_error,
        loc=raw.loc,
        generated=raw.generated,
        estimated_complexity=raw.complexity,
        imports=tuple(
            ImportEdge(raw.path, target, list(names), level, deferred)
            for target, names, level, deferred in raw.imports
        ),
        entry_reasons=tuple(raw.entry_reasons),
        signals=signals,
        symbols=_symbols(raw.path, raw.symbols) if raw.symbols is not None else None,
        routes=_routes(raw.path, raw.routes, raw.symbols.imports)
        if raw.routes is not None
        else None,
        measures=PythonMeasures(*raw.measures) if raw.measures is not None else None,
        style=StyleCounts(raw.style) if raw.style is not None else None,
    )


def read_native(
    core: Any, paths: Sequence[str], want_style: bool
) -> dict[str, NativeFacts]:
    """The core's facts for each path, by path."""
    return {
        raw.path: _native(raw)
        for chunk in chunks(paths)
        for raw in core.extract(chunk, want_style)
    }


@dataclass(frozen=True)
class SourceFacts:
    """What the core read from one JavaScript, TypeScript, Java or Go file."""

    imports: tuple[tuple[str, bool], ...]  # (target, deferred), in source order
    entry_reasons: tuple[str, ...]
    generated: bool = False
    style: StyleCounts | None = None  # JS and TS, when asked
    declares: tuple[str, ...] = ()  # Go only: its package-level names, sorted


class NativeSources:
    """The core's reading of the JS, TS, Java and Go files of a scan, by path.

    A file the core could not read is left out, so `get` returns None for it.
    """

    def __init__(self) -> None:
        self._found: dict[str, SourceFacts] = {}

    def prefetch(self, paths: Sequence[str], want_style: bool = False) -> None:
        """Read the files in one call; files the core could not read are left out."""
        core = load_core()
        for raw in core.extract_source(list(paths), want_style):
            if not raw.has_error:
                self._found[raw.path] = SourceFacts(
                    tuple(raw.imports),
                    tuple(raw.entry_reasons),
                    raw.generated,
                    StyleCounts(raw.style) if raw.style is not None else None,
                    tuple(raw.declares),
                )

    def get(self, path: str) -> SourceFacts | None:
        """The facts of a file the core read, else None."""
        return self._found.get(path)

    def read(self, path: str) -> SourceFacts | None:
        """The facts of a file, read now when the scan did not prefetch it; None if unreadable."""
        if path not in self._found:
            self.prefetch([path])
        return self._found.get(path)
