"""The project skill: this codebase's shape, from the facts `gnost onboard` wrote to insights.json.

How to run and test it, where it starts, what it must not import, which files matter and which
need care, and which GNOST tool answers which question. Nothing here depends on the clock.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from gnost.core.architecture import ArchitectureSettings
from gnost.skills.conventions import MAX_RULES, OwnRule
from gnost.skills.model import SkillDocument

TOP = 5  # items per list in the body; the reference has more
TOP_COMMANDS = 2  # commands per group in the body
TOP_REFERENCE = 25
QUICKSTART_GROUPS = ("install", "build", "run", "test", "check")
TOOLS = (
    "- Before changing a file: `gnost_file` (what it imports, who imports it).",
    "- Before a larger change: `gnost_changes <base>` (files and routes it reaches, risk, new cycles).",
    "- After editing: `gnost_check` on the file. `gnost_rules` lists what is checked.",
    "- To find your way: `gnost_overview`, `gnost_entry_points`, `gnost_hotspots`, `gnost_risk`.",
)


class ProjectSkill:
    """Builds the project skill from the parsed `insights.json`."""

    name = "gnost-project"

    def __init__(
        self,
        insights: Mapping[str, Any],
        architecture: ArchitectureSettings | None = None,
        own_rules: Sequence[OwnRule] = (),
    ) -> None:
        self.insights = insights
        self.architecture = architecture or ArchitectureSettings()
        self.own_rules = tuple(own_rules)

    def build(self) -> SkillDocument:
        """The skill, with longer lists in its reference."""
        info = self.insights.get("project", {})
        name = info.get("name") or "this project"
        body = [
            *self._summary(info),
            *_section("This project's own rules: read these first", self._own_rules()),
            *_section("Run and test", self._quickstart(TOP_COMMANDS)),
            *_section("Where it starts", self._entry_points(TOP)),
            *_section("Architecture rules", self._architecture()),
            *_section("Read these first", self._hotspots(TOP)),
            *_section("Handle with care", self._caution(TOP)),
            "## Ask GNOST",
            *TOOLS,
        ]
        reference = [
            f"# {name}: the lists in full",
            "",
            *_section("Commands", self._quickstart(TOP_REFERENCE)),
            *_section("Entry points", self._entry_points(TOP_REFERENCE)),
            *_section("Most imported files", self._hotspots(TOP_REFERENCE)),
            *_section("Caution areas", self._caution(TOP_REFERENCE)),
        ]
        return SkillDocument(
            name=self.name,
            title=f"{name}: project map",
            description=(
                f"How {name} is laid out: run and test commands, entry points, architecture rules, "
                "the files that matter and the files that need care. Use before exploring or "
                "changing this codebase."
            ),
            refresh="gnost skill --kind project",
            body=tuple(body),
            reference=tuple(reference),
        )

    def _summary(self, info: Mapping[str, Any]) -> list[str]:
        """The languages and framework line."""
        languages = ", ".join(
            f"{lang} ({_files(count)})"
            for lang, count in info.get("languages", {}).items()
        )
        framework = info.get("framework") or "none detected"
        return [f"Languages: {languages or 'none'}. Framework: {framework}.", ""]

    def _own_rules(self) -> list[str]:
        """The project's own agent instructions, so the agent reads them before this map."""
        shown = [rule.line for rule in self.own_rules[:MAX_RULES]]
        if len(self.own_rules) > MAX_RULES:
            shown.append(f"- and {len(self.own_rules) - MAX_RULES} more")
        return shown

    def _quickstart(self, limit: int) -> list[str]:
        """Run, test and check commands (not prerequisites), up to `limit` per group."""
        quickstart = self.insights.get("quickstart", {})
        lines: list[str] = []
        for group in QUICKSTART_GROUPS:
            commands = [s for s in quickstart.get(group, []) if s.get("command")]
            lines.extend(
                f"- {group}: `{s['text']}` ({s['source']})" for s in commands[:limit]
            )
        return lines

    def _entry_points(self, limit: int) -> list[str]:
        """Where the program starts, with the scripts run directly as one line, and the route count."""
        entries = self.insights.get("entry_points", [])
        scripts = [e["file"] for e in entries if e.get("priority") == "secondary"]
        lines = [
            f"- {e['file']}: {e['reason']}"
            for e in entries
            if e.get("priority") != "secondary"
        ][:limit]
        if scripts:
            more = f", and {len(scripts) - limit} more" if len(scripts) > limit else ""
            lines.append(
                f"- {len(scripts)} {'script' if len(scripts) == 1 else 'scripts'} run directly "
                f"(`__main__` guard): {', '.join(scripts[:limit])}{more}"
            )
        routes = self.insights.get("routes", [])
        if routes:
            lines.append(f"- {len(routes)} HTTP routes: ask `gnost_entry_points`.")
        return lines

    def _architecture(self) -> list[str]:
        """The `[architecture]` rules as sentences."""
        lines = [
            f"- Code under {', '.join(rule.sources)} must not import {', '.join(rule.forbidden)}"
            + (f" (rule: {rule.name})." if rule.name else ".")
            for rule in self.architecture.forbidden
        ]
        if self.architecture.layers:
            order = ", ".join(self.architecture.layers)
            lines.append(
                f"- Layers, top to bottom: {order}. A file must not import a layer above its own."
            )
        return lines

    def _hotspots(self, limit: int) -> list[str]:
        """The most imported files."""
        spots = self.insights.get("hotspots", [])
        return [
            f"- {h['file']}: imported by {_files(h['fan_in'])}, imports {h['fan_out']}"
            for h in spots[:limit]
        ]

    def _caution(self, limit: int) -> list[str]:
        """The files that need care, with why."""
        areas = self.insights.get("caution_areas", [])
        return [f"- {a['path']}: {a['description']}" for a in areas[:limit]]


def _files(count: int) -> str:
    """ "1 file" or "3 files"."""
    return f"{count} file" + ("" if count == 1 else "s")


def _section(title: str, lines: Sequence[str]) -> list[str]:
    """A heading and its lines plus a blank line, or nothing when there are no lines."""
    return [f"## {title}", *lines, ""] if lines else []
