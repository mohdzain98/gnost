"""The Go adapter: entry points, imports and declared names from the Rust core, framework from go.mod."""

from __future__ import annotations

import os
import re

from gnost.facts.native import NativeSources
from gnost.languages.base import EntryPoint, ImportEdge, LanguageAdapter
from gnost.languages.gomod import parse_go_mod
from gnost.languages.manifests import find_manifests, read_text

_MAJOR_VERSION = re.compile(r"/v\d+$")
_NOT_PROJECT = {"vendor", "testdata"}  # their go.mod files describe other projects


class GoAdapter(LanguageAdapter):
    """Turns what the core read from Go files into entry points and import edges."""

    name = "go"
    extensions = [".go"]

    # (module path in go.mod without its major version, label), strongest first.
    FRAMEWORKS = (
        ("github.com/gin-gonic/gin", "Gin"),
        ("github.com/labstack/echo", "Echo"),
        ("github.com/gofiber/fiber", "Fiber"),
        ("github.com/go-chi/chi", "Chi"),
        ("github.com/gorilla/mux", "Gorilla Mux"),
        ("google.golang.org/grpc", "gRPC"),
        ("github.com/spf13/cobra", "Cobra"),
    )

    def __init__(self) -> None:
        self.native = NativeSources()

    def prefetch(self, files: list[str]) -> None:
        self.native.prefetch(files)

    def detect_entry_points(self, files: list[str]) -> list[EntryPoint]:
        return [
            EntryPoint(file=file, reason=reason)
            for file in files
            for read in [self.native.read(file)]
            if read is not None
            for reason in read.entry_reasons
        ]

    def detect_imports(self, file_path: str, content: str) -> list[ImportEdge]:
        """One edge per import path, and one with target "" for names of the same package.

        The core reads the file from disk (`content` is not used).
        """
        read = self.native.read(file_path)
        if read is None:
            return []
        names: dict[str, list[str]] = {}
        whole: set[str] = set()  # imported without a known name: the whole package
        for target, _ in read.imports:
            path, _, name = target.partition("#")
            used = names.setdefault(path, [])
            if name:
                used.append(name)
            else:
                whole.add(path)
        return [
            ImportEdge(source=file_path, target=p, names=[] if p in whole else used)
            for p, used in names.items()
        ]

    def declared_names(self, file_path: str) -> list[str]:
        read = self.native.read(file_path)
        return list(read.declares) if read is not None else []

    def is_generated(self, file_path: str) -> bool:
        read = self.native.read(file_path)
        return read is not None and read.generated

    def detect_framework_from_manifest(self, root: str) -> str | None:
        """The strongest framework each go.mod requires directly, or None."""
        labels: list[str] = []
        for path in find_manifests(root, lambda name: name == "go.mod"):
            if _NOT_PROJECT & set(os.path.relpath(path, root).split(os.sep)):
                continue
            requires = parse_go_mod(read_text(path)).requires
            required = {_MAJOR_VERSION.sub("", module) for module in requires}
            label = next((n for m, n in self.FRAMEWORKS if m in required), None)
            if label and label not in labels:
                labels.append(label)
        return ", ".join(labels) or None

    def detect_framework(self, files: list[str]) -> str | None:
        """None: a framework is always required in go.mod, so the source adds nothing."""
        return None
