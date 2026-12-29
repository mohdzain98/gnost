# gnost/languages/java.py

from typing import List, Optional

from gnost.facts.native import NativeSources
from gnost.languages.base import LanguageAdapter, EntryPoint, ImportEdge
from gnost.languages.manifests import find_manifests, read_text


class JavaAdapter(LanguageAdapter):
    name = "java"
    extensions = [".java"]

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
        """Explicit imports plus references to classes of the same package.

        Java needs no import for a class in the same package, so the Rust core also finds the
        names the file uses (`package.Name` candidates; the resolver keeps the real files).
        The core reads the file from disk (`content` is not used).
        """
        read = self.native.read(file_path)
        if read is None:
            return []
        return [ImportEdge(source=file_path, target=t) for t, _ in read.imports]

    # -------------------------
    # Framework Detection
    # -------------------------

    # (marker found in pom.xml / build.gradle, label), strongest first.
    BUILD_FILE_MARKERS = [
        ("spring-boot", "Spring Boot"),
        ("org.springframework", "Spring Framework"),
        ("io.quarkus", "Quarkus"),
        ("io.micronaut", "Micronaut"),
        ("com.android.", "Android"),
    ]
    BUILD_FILES = {"pom.xml", "build.gradle", "build.gradle.kts"}

    def detect_framework_from_manifest(self, root: str) -> Optional[str]:
        labels: List[str] = []
        for path in find_manifests(root, lambda name: name in self.BUILD_FILES):
            text = read_text(path)
            for marker, label in self.BUILD_FILE_MARKERS:
                if marker in text:
                    if label not in labels:
                        labels.append(label)
                    break
        return ", ".join(labels) or None

    def detect_framework(self, files: List[str]) -> Optional[str]:
        for file in files:
            try:
                with open(file, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except Exception:
                continue

            if "@SpringBootApplication" in content:
                return "Spring Boot"

            if "org.springframework" in content:
                return "Spring Framework"

        return "Plain Java"
