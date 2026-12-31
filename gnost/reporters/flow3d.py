"""The 3D flow page (`flow-3d.html`): the import graph as folder clusters you can fly through.

Built from the insights JSON (`graph`, `cycles`, `entry_points`), so it can be written by
`gnost onboard --3d` or later from `.gnost/insights.json` by `gnost open flow --3d`. The 3D
library is about 1.4 MB, so it is inlined only into this page, never into flow.html.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Set

from gnost.core.cycles import DEFERRED, IMPORT_TIME
from gnost.reporters.diagram_viewer import (
    TEMPLATES_DIR,
    _fill,
    _inline,
    _js_json,
    template_script,
)

LIBRARY = "3d-force-graph.min.js"


class Flow3dData:
    """Turns an insights payload into the nodes and links the 3D page draws.

    Nodes carry their folder, import counts, entry-point flag and circular-import kind;
    links say whether they cross folders and which kind of cycle they close, if any.
    """

    def __init__(self, payload: Dict[str, Any]) -> None:
        self.payload = payload

    def build(self) -> Dict[str, Any]:
        """The page's data: {project, nodes, links, cycles}."""
        graph = self.payload.get("graph") or {}
        files: List[str] = list(dict.fromkeys(graph.get("nodes") or []))
        known = set(files)
        edges = [
            e
            for e in graph.get("edges") or []
            if e.get("source") in known and e.get("target") in known
        ]
        cycle_of = self._cycle_kinds()
        entry = {e.get("file") for e in self.payload.get("entry_points") or []}
        outs: Dict[str, Set[str]] = {f: set() for f in files}
        ins: Dict[str, Set[str]] = {f: set() for f in files}
        for e in edges:
            outs[e["source"]].add(e["target"])
            ins[e["target"]].add(e["source"])
        nodes = [
            {
                "id": f,
                "name": f.rsplit("/", 1)[-1],
                "folder": f.rsplit("/", 1)[0] if "/" in f else "",
                "inn": len(ins[f]),
                "out": len(outs[f]),
                "entry": f in entry,
                "cyc": (
                    IMPORT_TIME
                    if IMPORT_TIME in cycle_of.get(f, {})
                    else DEFERRED
                    if DEFERRED in cycle_of.get(f, {})
                    else ""
                ),
            }
            for f in files
        ]
        links = [
            {
                "source": e["source"],
                "target": e["target"],
                "cross": self._folder(e["source"]) != self._folder(e["target"]),
                "deferred": bool(e.get("deferred")),
                "cycle": self._shared_cycle(
                    cycle_of, e["source"], e["target"], bool(e.get("deferred"))
                ),
            }
            for e in edges
        ]
        project = (self.payload.get("project") or {}).get("name") or "project"
        cycles = [
            {"kind": c.get("kind", ""), "files": list(c.get("files") or [])}
            for c in self.payload.get("cycles") or []
        ]
        return {"project": project, "nodes": nodes, "links": links, "cycles": cycles}

    @staticmethod
    def _folder(path: str) -> str:
        return path.rsplit("/", 1)[0] if "/" in path else ""

    def _cycle_kinds(self) -> Dict[str, Dict[str, int]]:
        """Each file's group index for each kind, including overlapping groups."""
        found: Dict[str, Dict[str, int]] = {}
        for index, cycle in enumerate(self.payload.get("cycles") or []):
            for path in cycle.get("files") or []:
                found.setdefault(path, {})[cycle.get("kind", "")] = index
        return found

    @staticmethod
    def _shared_cycle(
        cycle_of: Dict[str, Dict[str, int]], a: str, b: str, deferred: bool
    ) -> str:
        """The kind of the cycle a link closes, or "" when its files share none."""
        first, second = cycle_of.get(a, {}), cycle_of.get(b, {})
        if IMPORT_TIME in first and first[IMPORT_TIME] == second.get(IMPORT_TIME):
            return DEFERRED if deferred else IMPORT_TIME
        if DEFERRED in first and first[DEFERRED] == second.get(DEFERRED):
            return DEFERRED
        return ""


class Flow3dPage:
    """Renders `flow-3d.html`: the template, the inlined 3D library and the data.

    Names are escaped in the page (they are set as text, and the hover card escapes them).
    """

    TEMPLATE = os.path.join(TEMPLATES_DIR, "flow_3d.html")

    def __init__(self, payload: Dict[str, Any]) -> None:
        self.data = Flow3dData(payload).build()

    def render(self) -> str:
        """The self-contained page; it needs no network."""
        with open(self.TEMPLATE, encoding="utf-8") as handle:
            template = handle.read()
        title = f"{self.data['project']} · 3D flow".replace("<", "&lt;")
        return _fill(
            template,
            {
                "__TITLE__": title,
                "__LIBS__": _inline(LIBRARY),
                "__DATA__": _js_json(self.data),
                "__APP__": template_script("flow_3d.js"),
            },
        )
