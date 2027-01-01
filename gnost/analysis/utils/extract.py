"""Helpers for collecting the source files that ``gnost analyze`` inspects.

The ``Extract`` class holds the supported extensions (see ``AnalysisLanguages``) and
the directory names that are always skipped, and can unpack zip archives.
"""

import os
import zipfile
import tempfile
from pathlib import Path
from typing import Iterable, Iterator, List, Set, Tuple
from gnost.analysis.languages import AnalysisLanguages
from gnost.scanner.filters import GO_PACKAGE_DIRS, is_virtualenv_dir
from gnost.utils.logger import AppLogger

logger = AppLogger.get_logger()


class Extract:
    CODE_EXTS: Set[str] = AnalysisLanguages().extensions()

    EXCLUDE_DIRS: Set[str] = {
        "__MACOSX",
        ".git",
        ".hg",
        ".svn",
        ".idea",
        ".vscode",
        "__pycache__",
        ".mypy_cache",
        ".pytest_cache",
        "node_modules",
        "venv",
        ".venv",
        "env",
        ".env",
    }

    @staticmethod
    def resolve_dest_folder(arg: str):
        host = os.getenv("HOST", "localhost").lower()

        base_path_lh = Path.cwd() / "user_project"
        base_path_prod = Path(tempfile.gettempdir()) / "user_project"

        if host == "localhost":
            base = base_path_lh
        elif host == "prod":
            base = base_path_prod
        else:
            raise ValueError(f"Unsupported HOST: {host}")

        return base / "single_file" if arg == "file" else base

    @staticmethod
    def safe_extract_zip(zf: zipfile.ZipFile, dest: Path, ignore_hidden_top_level=True):
        """Safely extract ZIP into dest, preventing zip-slip.
        Optionally skip top-level hidden/metadata entries ('.*', likely junk).
        """
        dest = dest.resolve()
        for member in zf.infolist():
            # Normalize and guard against traversal
            member_path = Path(member.filename)
            # Optionally skip hidden top-level entries (e.g., .git/, .DS_Store, __MACOSX/)
            if ignore_hidden_top_level and len(member_path.parts) > 0:
                top = member_path.parts[0]
                if top.startswith("."):
                    continue  # skip .git, .DS_Store, etc.

            # Final resolved path
            target_path = (dest / member.filename).resolve()
            if not str(target_path).startswith(str(dest)):
                raise RuntimeError(f"Blocked unsafe path: {member.filename}")

            if member.is_dir():
                target_path.mkdir(parents=True, exist_ok=True)
            else:
                target_path.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(member) as src, open(target_path, "wb") as out:
                    out.write(src.read())

    @staticmethod
    def is_hidden_dir(p: Path) -> bool:
        name = p.name
        return name.startswith(".") or name in Extract.EXCLUDE_DIRS

    @staticmethod
    def is_code_file(p: Path, exts: Iterable[str]) -> bool:
        # Skip dot-underscore resource-fork junk from macOS
        if p.name.startswith("._"):
            return False
        return p.is_file() and p.suffix.lower() in exts

    @staticmethod
    def exts_inside(folder: Path, exts: Set[str]) -> Set[str]:
        """Which of `exts` to read in a folder; empty for one that is skipped.

        `env` is skipped, but it can also be a Go package: then only its `.go` files count.
        """
        if not Extract.is_hidden_dir(folder):
            return exts
        if folder.name in GO_PACKAGE_DIRS and not is_virtualenv_dir(str(folder)):
            return exts & {".go"}
        return set()

    @staticmethod
    def walk_code_files(root: Path, exts: Iterable[str]) -> Iterator[Path]:
        """Every code file under root; skipped folders are never opened."""
        stack: List[Tuple[Path, Set[str]]] = [(root, set(exts))]
        while stack:
            folder, wanted = stack.pop()
            try:
                for entry in folder.iterdir():
                    if entry.is_dir():
                        inside = Extract.exts_inside(entry, wanted)
                        if inside:
                            stack.append((entry, inside))
                    elif Extract.is_code_file(entry, wanted):
                        yield entry
            except PermissionError:
                continue  # just skip unreadable dirs

    @staticmethod
    def count_code_files(root: Path, exts: Iterable[str]) -> int:
        """Count code files under root while pruning excluded/hidden dirs."""
        return sum(1 for _ in Extract.walk_code_files(root, exts))

    @staticmethod
    def first_level_code_files(root: Path, exts: Iterable[str]) -> int:
        try:
            return sum(1 for p in root.iterdir() if Extract.is_code_file(p, exts))
        except PermissionError:
            return 0

    @staticmethod
    def filtered_subdirs(root: Path, exts: Iterable[str] = CODE_EXTS) -> List[Path]:
        """Sub-folders that are not skipped, and an `env` that holds Go code."""
        wanted = set(exts)
        try:
            folders = [d for d in root.iterdir() if d.is_dir()]
        except PermissionError:
            return []
        return [
            d
            for d in folders
            if not Extract.is_hidden_dir(d)
            or Extract.count_code_files(d, Extract.exts_inside(d, wanted)) > 0
        ]

    @staticmethod
    def find_best_project_root(base: Path, exts: Iterable[str] = CODE_EXTS) -> Path:
        """The folder to analyze: `base`, or the project inside single wrapper folders.

        Only steps down when `base` has no code of its own and exactly one sub-folder
        (an unzipped archive); never picks one sub-folder out of several (that chose `tests/`).
        """
        base = base.resolve()
        if not base.is_dir() or Extract.first_level_code_files(base, exts) > 0:
            return base
        subs = Extract.filtered_subdirs(base, exts)
        if len(subs) == 1 and Extract.count_code_files(subs[0], exts) > 0:
            return Extract.find_best_project_root(subs[0], exts)
        return base
