"""Reading go.mod files: the module path and the direct requirements.

Used by the Go adapter (framework) and the import resolver (which folder an import path means).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GoMod:
    """The parts of a go.mod GNOST uses."""

    module: str | None  # None when the file has no `module` line
    requires: tuple[str, ...]  # module paths, without the `// indirect` ones


def parse_go_mod(text: str) -> GoMod:
    """Read a go.mod; directives can stand alone or in a `verb ( ... )` block."""
    module: str | None = None
    requires: list[str] = []
    block: str | None = None

    for line in text.splitlines():
        code, _, comment = line.partition("//")
        tokens = code.replace("(", " ( ").replace(")", " ) ").split()
        if not tokens:
            continue
        if tokens[0] == ")":
            block = None
            continue
        if tokens[1:] == ["("]:
            block = tokens[0]
            continue

        verb, args = (block, tokens) if block else (tokens[0], tokens[1:])
        if not args:
            continue
        path = args[0].strip('"`')
        if verb == "module" and module is None:
            module = path or None
        elif verb == "require" and not _is_indirect(comment):
            requires.append(path)

    return GoMod(module, tuple(requires))


def _is_indirect(comment: str) -> bool:
    return comment.partition(";")[0].strip() == "indirect"
