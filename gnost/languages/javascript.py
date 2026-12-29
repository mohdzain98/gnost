# gnost/languages/javascript.py

import json
import os
from typing import List, Optional

from gnost.facts.native import NativeSources
from gnost.languages.base import LanguageAdapter, EntryPoint, ImportEdge
from gnost.languages.manifests import find_manifests


class JavaScriptAdapter(LanguageAdapter):
    name = "javascript"
    extensions = [".js", ".jsx", ".mjs", ".cjs"]
    entry_stems = {"index", "main", "server", "app"}

    def __init__(self) -> None:
        self.native = NativeSources()

    def prefetch(self, files: List[str]) -> None:
        self.native.prefetch(files)

    # -------------------------
    # Entry Points
    # -------------------------

    def detect_entry_points(self, files: List[str]) -> List[EntryPoint]:
        entry_points: List[EntryPoint] = []

        for file in files:
            stem, ext = os.path.splitext(os.path.basename(file).lower())

            if stem in self.entry_stems and ext in self.extensions:
                entry_points.append(
                    EntryPoint(file=file, reason="Common JS entry filename")
                )

            read = self.native.read(file)
            if read is not None:
                entry_points.extend(
                    EntryPoint(file=file, reason=r) for r in read.entry_reasons
                )

        return entry_points

    # -------------------------
    # Imports
    # -------------------------

    def detect_imports(self, file_path: str, content: str) -> List[ImportEdge]:
        """Imports with a flag for those that do not run when the module loads
        (dynamic `import()` and `import type`), so they cannot cause an
        import-time cycle. One eager import of a target makes its edge eager.

        The Rust core reads the file from disk (`content` is not used); an unreadable file has none."""
        read = self.native.read(file_path)
        deferred: dict = {}
        for target, is_deferred in read.imports if read is not None else ():
            deferred[target] = deferred.get(target, True) and is_deferred
        return [
            ImportEdge(source=file_path, target=t, deferred=d)
            for t, d in deferred.items()
        ]

    # -------------------------
    # Framework Detection
    # -------------------------

    # (dependency, label), strongest first. A meta-framework wins over the
    # library it is built on (Next.js over React).
    FRAMEWORK_DEPENDENCIES = [
        ("next", "Next.js"),
        ("nuxt", "Nuxt"),
        ("@sveltejs/kit", "SvelteKit"),
        ("@nestjs/core", "NestJS"),
        ("@angular/core", "Angular"),
        ("@remix-run/react", "Remix"),
        ("astro", "Astro"),
        ("react-native", "React Native"),
        ("react", "React"),
        ("vue", "Vue"),
        ("svelte", "Svelte"),
        ("solid-js", "Solid"),
        ("express", "Express"),
        ("fastify", "Fastify"),
        ("koa", "Koa"),
    ]
    # Build tools worth naming next to a UI library, e.g. "React (Vite)".
    BUNDLERS = [("vite", "Vite")]

    def detect_framework_from_manifest(self, root: str) -> Optional[str]:
        """Read package.json files near the root (monorepos keep them in subfolders)."""
        labels: List[str] = []
        for path in find_manifests(root, lambda name: name == "package.json"):
            label = self._framework_from_package_json(path)
            if label and label not in labels:
                labels.append(label)
        return ", ".join(labels) or None

    def _framework_from_package_json(self, path: str) -> Optional[str]:
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return None
        if not isinstance(data, dict):
            return None

        deps: set = set()
        for key in ("dependencies", "devDependencies", "peerDependencies"):
            section = data.get(key)
            if isinstance(section, dict):
                deps.update(section)

        for dependency, label in self.FRAMEWORK_DEPENDENCIES:
            if dependency in deps:
                bundlers = [name for dep, name in self.BUNDLERS if dep in deps]
                if bundlers and label in {"React", "Vue", "Svelte", "Solid"}:
                    return f"{label} ({', '.join(bundlers)})"
                return label
        return None

    def detect_framework(self, files: List[str]) -> Optional[str]:
        for file in files:
            try:
                with open(file, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except Exception:
                continue

            if "express(" in content:
                return "Express"
            if "@nestjs" in content:
                return "NestJS"

        return None
