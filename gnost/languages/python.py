# gnost/languages/python.py

import os
import re
from typing import List, Optional

from gnost.facts import FactsStore, FrameworkSignals
from gnost.utils.paths import base
from gnost.languages.base import LanguageAdapter, EntryPoint, ImportEdge
from gnost.languages.manifests import find_manifests, read_text


class PythonAdapter(LanguageAdapter):
    name = "python"
    extensions = [".py"]

    # -------------------------
    # Facts (entry points, imports, framework signals)
    # -------------------------

    def _store(self) -> FactsStore:
        """The scanner's facts store, or a private one when the adapter is used on its own."""
        if self.facts is None:
            self.facts = FactsStore()
        return self.facts

    def detect_entry_points(self, files: List[str]) -> List[EntryPoint]:
        entry_points: List[EntryPoint] = []
        store = self._store()

        for file in files:
            if not file.endswith(".py"):
                continue
            facts = store.get(file)
            if facts is None:
                continue
            for reason in facts.entry_reasons:
                entry_points.append(EntryPoint(file=file, reason=reason))

        return entry_points

    def detect_imports(self, file_path: str, content: str) -> List[ImportEdge]:
        store = self._store()
        # a file the core read is not parsed again from the text
        facts = (
            store.get(file_path)
            if store.has_native(file_path)
            else store.get(file_path, content)
        )
        return list(facts.imports) if facts else []

    # -------------------------
    # Framework Detection
    # -------------------------

    # (package name, label), most specific first.
    FRAMEWORK_PACKAGES = [
        ("django", "Django"),
        ("fastapi", "FastAPI"),
        ("flask", "Flask"),
        ("litestar", "Litestar"),
        ("sanic", "Sanic"),
        ("tornado", "Tornado"),
        ("aiohttp", "aiohttp"),
        ("starlette", "Starlette"),
        ("streamlit", "Streamlit"),
        ("gradio", "Gradio"),
    ]

    def detect_framework_from_manifest(self, root: str) -> Optional[str]:
        """Read dependencies from pyproject.toml, requirements*.txt and Pipfile.

        Returns "" when manifests declare dependencies but none is a known framework, so the
        source-based guess does not override what the project declares.
        """
        labels: List[str] = []
        found_manifest = False
        for path in find_manifests(root, self._is_python_manifest):
            deps = self._dependencies(path)
            found_manifest = found_manifest or bool(deps)
            for package, label in self.FRAMEWORK_PACKAGES:
                if package in deps:
                    if label not in labels:
                        labels.append(label)
                    break
        if labels:
            return ", ".join(labels)
        return "" if found_manifest else None

    @staticmethod
    def _is_python_manifest(name: str) -> bool:
        return name in {"pyproject.toml", "Pipfile"} or (
            name.startswith("requirements") and name.endswith(".txt")
        )

    def _dependencies(self, path: str) -> set:
        text = read_text(path)
        name = os.path.basename(path)
        if name == "pyproject.toml":
            raw = self._pyproject_dependencies(text)
        elif name == "Pipfile":
            raw = re.findall(r"^\s*([A-Za-z0-9_.\-]+)\s*=", text, re.MULTILINE)
        else:
            raw = re.findall(r"^\s*([A-Za-z0-9][A-Za-z0-9_.\-]*)", text, re.MULTILINE)
        return {re.sub(r"[-_.]+", "-", d).lower() for d in raw}

    _REQUIREMENT_RE = re.compile(r"""["']([A-Za-z0-9][A-Za-z0-9_.\-]*)""")

    def _pyproject_dependencies(self, text: str) -> List[str]:
        """Names from [project] dependencies, optional/group tables and Poetry."""
        names: List[str] = []
        m = re.search(r"^dependencies\s*=\s*\[(.*?)\]", text, re.MULTILINE | re.DOTALL)
        if m:
            names += self._REQUIREMENT_RE.findall(m.group(1))

        sections = re.split(r"^\[([^\]]+)\]\s*$", text, flags=re.MULTILINE)
        for header, body in zip(sections[1::2], sections[2::2]):
            header = header.strip()
            if header in ("project.optional-dependencies", "dependency-groups"):
                names += self._REQUIREMENT_RE.findall(body)
            elif header.startswith("tool.poetry") and header.endswith("dependencies"):
                names += re.findall(
                    r"^\s*([A-Za-z0-9][A-Za-z0-9_.\-]*)\s*=", body, re.MULTILINE
                )
        return names

    def detect_framework(self, files: List[str]) -> Optional[str]:
        store = self._store()
        for file in files:
            if not file.endswith(".py"):
                continue
            facts = store.get(file)
            found = self._framework_in_signals(facts.signals) if facts else None
            if found:
                return found

        return None

    @staticmethod
    def _framework_in_signals(signals: Optional[FrameworkSignals]) -> Optional[str]:
        """Framework from real imports or app construction, not from text."""
        if signals is None:
            return None
        for module, call, label in (
            ("fastapi", "FastAPI", "FastAPI"),
            ("flask", "Flask", "Flask"),
            ("django", "", "Django"),
        ):
            if module in signals.imported or (call and call in signals.called):
                return label
        return None

    # -------------------------
    # Naming Heuristics
    # -------------------------

    def is_entry_file_name(self, file_path: str) -> bool:
        file_name = base(file_path).lower()
        return file_name in {
            "app.py",
            "main.py",
            "server.py",
            "manage.py",
            "wsgi.py",
            "asgi.py",
            "__main__.py",
        }
