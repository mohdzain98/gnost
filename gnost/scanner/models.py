# gnost/scanner/models.py

from typing import TYPE_CHECKING, Dict, List, Optional
from dataclasses import dataclass, field

from gnost.languages.base import EntryPoint, ImportEdge

if TYPE_CHECKING:
    from gnost.facts import FactsStore
    from gnost.routes.models import Route


@dataclass
class FileInfo:
    path: str
    language: str
    imports: List[ImportEdge]
    # Package-level names the file declares; only Go needs them (see gnost.core.go_packages).
    declares: List[str] = field(default_factory=list)
    # The core saw a "generated" marker; set for Go only, others are checked by gnost.core.caution.
    generated: bool = False


@dataclass
class ScanResult:
    root: str
    languages: Dict[str, int]
    files: List[FileInfo]
    entry_points: List[EntryPoint]
    framework: Optional[str]
    # HTTP endpoints and their handlers; filled in after the scan (gnost.routes).
    routes: List["Route"] = field(default_factory=list)
    # The facts read during the scan; the route finder, call graph and caution scorer reuse
    # them so no file is parsed twice. None for a ScanResult built by hand (tests).
    facts: Optional["FactsStore"] = field(default=None, repr=False, compare=False)

    def facts_store(self) -> "FactsStore":
        """The scan's facts store, or a new empty one when this result was built without a scan."""
        if self.facts is None:
            from gnost.facts import FactsStore

            self.facts = FactsStore()
        return self.facts
