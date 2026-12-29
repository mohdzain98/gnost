"""Per-file symbols for the call graph: functions, classes, imports and the calls each makes.

Read by the Rust core. Resolving the calls across files into a graph stays in
`gnost.core.callgraph`.
"""

from __future__ import annotations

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
