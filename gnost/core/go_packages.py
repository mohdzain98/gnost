"""Resolve Go imports to files: import path -> module (go.mod) -> folder -> declaring files.

A Go import names a folder, not a file, and files of one folder use each other without an import.
The names a file uses, matched with the names each file declares, give file-level edges.
"""

from __future__ import annotations

import os
from typing import Iterable

from gnost.languages.base import ImportEdge
from gnost.languages.gomod import parse_go_mod
from gnost.languages.manifests import read_text
from gnost.scanner.models import FileInfo


class GoPackages:
    """The Go packages (folders) and modules of a scan.

    Folders are relative to the scan root, with forward slashes; "" is the root itself.
    """

    def __init__(self, root: str, files: Iterable[FileInfo]) -> None:
        self._root = root
        self._declares: dict[str, set[str]] = {}
        self._folder_of: dict[str, str] = {}
        self._files_in: dict[str, list[str]] = {}
        go_files = (f for f in files if f.language == "go")
        for info in sorted(go_files, key=lambda f: f.path):
            folder = self._relative(os.path.dirname(info.path))
            self._declares[info.path] = set(info.declares)
            self._folder_of[info.path] = folder
            self._files_in.setdefault(folder, []).append(info.path)

        self._module_dir: dict[str, str | None] = {}  # folder -> folder of its go.mod
        self._modules: dict[str, list[str]] = {}  # module path -> folders of its go.mod
        self._index_modules()

    def resolve(self, edge: ImportEdge) -> list[str]:
        """Files an edge points at; nothing for the standard library and third-party packages."""
        if not edge.target:  # names of the source's own package
            return self._declaring(self._folder_of.get(edge.source), edge.names)

        folder = self._package_folder(edge)
        if folder is None:
            return []
        return self._declaring(folder, edge.names) or list(self._files_in[folder])

    def _relative(self, folder: str) -> str:
        rel = os.path.relpath(folder or ".", self._root).replace(os.sep, "/")
        return "" if rel == "." else rel

    def _index_modules(self) -> None:
        for folder in sorted(self._files_in):
            self._find_module(folder)
        homes = {home for home in self._module_dir.values() if home is not None}
        for home in sorted(homes, key=lambda h: (h.count("/"), h)):
            module = parse_go_mod(read_text(self._go_mod(home))).module
            if module:
                self._modules.setdefault(module, []).append(home)

    def _go_mod(self, folder: str) -> str:
        return os.path.join(self._root, *folder.split("/"), "go.mod")

    def _find_module(self, folder: str) -> str | None:
        """The nearest folder with a go.mod, from `folder` up to the scan root."""
        passed: list[str] = []
        home: str | None = None
        current = folder
        while True:
            if current in self._module_dir:
                home = self._module_dir[current]
                break
            passed.append(current)
            if os.path.isfile(self._go_mod(current)):
                home = current
                break
            if not current:
                break
            current = current.rpartition("/")[0]
        self._module_dir.update(dict.fromkeys(passed, home))
        return home

    def _package_folder(self, edge: ImportEdge) -> str | None:
        """The folder of an import path, in the module with the longest matching path."""
        module, rest = edge.target, ""
        while module not in self._modules:
            module, slash, last = module.rpartition("/")
            if not slash:
                return None
            rest = f"{last}/{rest}" if rest else last

        # Several go.mod files can name the same module (examples): the source's own comes first.
        own = self._module_dir.get(self._folder_of.get(edge.source, ""))
        for home in sorted(self._modules[module], key=lambda h: h != own):
            folder = "/".join(part for part in (home, rest) if part)
            if folder in self._files_in and self._module_dir[folder] == home:
                return folder
        return None

    def _declaring(self, folder: str | None, names: list[str]) -> list[str]:
        """Files of the folder that declare at least one of the names."""
        if folder is None:
            return []
        wanted = set(names)
        return [p for p in self._files_in[folder] if wanted & self._declares[p]]
