"""Writers: put a skill where each coding agent reads it.

One class per target, registered in `WRITERS` by name; a new agent is a new class. Files are
rewritten only when their text changes, and a dry run writes nothing.
"""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from gnost.skills.model import SkillDocument
from gnost.utils.markers import replace_block

YAML_UNSAFE = re.compile(r": | #|^[-?:,\[\]{}#&*!|>'\"%@`]|\s$")


@dataclass(frozen=True)
class WriteResult:
    """What happened to one file: created, updated, unchanged, or the dry-run versions."""

    path: Path
    status: str


class SkillWriter(ABC):
    """Base: subclasses turn skills into files by implementing `files`."""

    name = ""
    help = ""
    hint = ""  # a note shown after the writer ran, for what the agent needs besides the files

    @abstractmethod
    def files(self, skills: Sequence[SkillDocument], root: Path) -> dict[Path, str]:
        """The files to write (path to full text); may read existing ones to merge."""

    def installed(self, skill: SkillDocument, root: Path) -> bool:
        """True when this writer has already put the skill under `root`."""
        return any(path.exists() for path in self.files([skill], root))

    def write(
        self, skills: Sequence[SkillDocument], root: Path, dry_run: bool = False
    ) -> list[WriteResult]:
        """Write the files under `root`, skipping those that already have this text."""
        results: list[WriteResult] = []
        for path, text in self.files(skills, root).items():
            old = path.read_text(encoding="utf-8") if path.exists() else None
            if old == text:
                results.append(WriteResult(path, "unchanged"))
                continue
            verb = "update" if old is not None else "create"
            if not dry_run:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            results.append(
                WriteResult(path, f"would {verb}" if dry_run else f"{verb}d")
            )
        return results


def _yaml_text(value: str) -> str:
    """The value as YAML text, quoted when a plain scalar would not read back the same."""
    if YAML_UNSAFE.search(value):
        return json.dumps(value, ensure_ascii=False)  # a JSON string is a YAML string
    return value


def _frontmatter(fields: dict[str, str], raw: Sequence[str] = ()) -> str:
    """The `---` block; keys in `raw` are written as they are (Cursor reads its globs itself)."""
    shown = (
        f"{key}: {value if key in raw else _yaml_text(value)}"
        for key, value in fields.items()
        if value
    )
    return "\n".join(["---", *shown, "---", ""])


def _page(skill: SkillDocument, link: str = "") -> str:
    """Title, generated note and body; `link` adds a pointer to the reference file."""
    parts = [
        f"# {skill.title}",
        "",
        f"<!-- {skill.generated_note} -->",
        "",
        *skill.body,
    ]
    if link:
        parts += ["", link]
    return "\n".join(parts) + "\n"


def _demote(lines: Sequence[str]) -> list[str]:
    """Headings one level deeper, for a skill nested under another heading."""
    return [f"#{line}" if line.startswith("#") else line for line in lines]


def _reference_page(skill: SkillDocument) -> str:
    """The reference file text."""
    return "\n".join([f"<!-- {skill.generated_note} -->", "", *skill.reference]) + "\n"


class ClaudeSkillsWriter(SkillWriter):
    """`.claude/skills/<name>/SKILL.md` and `reference.md` (the Agent Skills layout)."""

    name = "claude-skills"
    help = "Agent Skills: .claude/skills/<name>/SKILL.md (Claude Code and compatible agents)"
    base = (".claude", "skills")

    def files(self, skills: Sequence[SkillDocument], root: Path) -> dict[Path, str]:
        out: dict[Path, str] = {}
        for skill in skills:
            folder = root.joinpath(*self.base, skill.name)
            head = _frontmatter({"name": skill.name, "description": skill.description})
            link = (
                "The full list is in [reference.md](reference.md)."
                if skill.reference
                else ""
            )
            out[folder / "SKILL.md"] = head + "\n" + _page(skill, link)
            if skill.reference:
                out[folder / "reference.md"] = _reference_page(skill)
        return out


class ClaudeRulesWriter(SkillWriter):
    """`.claude/rules/<name>.md`, loaded when Claude Code reads a file the skill applies to."""

    name = "claude-rules"
    help = "Claude Code rules: .claude/rules/<name>.md (path-scoped)"

    def files(self, skills: Sequence[SkillDocument], root: Path) -> dict[Path, str]:
        out: dict[Path, str] = {}
        for skill in skills:
            head = ""
            if skill.paths:
                globs = "\n".join(f'  - "{glob}"' for glob in skill.paths)
                head = f"---\npaths:\n{globs}\n---\n\n"
            out[root / ".claude" / "rules" / f"{skill.name}.md"] = head + _page(skill)
        return out


class CursorWriter(SkillWriter):
    """`.cursor/rules/<name>.mdc`, attached by Cursor to matching files."""

    name = "cursor"
    help = "Cursor rules: .cursor/rules/<name>.mdc"

    def files(self, skills: Sequence[SkillDocument], root: Path) -> dict[Path, str]:
        out: dict[Path, str] = {}
        for skill in skills:
            head = _frontmatter(
                {
                    "description": skill.description,
                    "globs": ",".join(skill.paths),
                    "alwaysApply": "false" if skill.paths else "true",
                },
                raw=("globs",),
            )
            out[root / ".cursor" / "rules" / f"{skill.name}.mdc"] = (
                head + "\n" + _page(skill)
            )
        return out


class AgentsSkillsWriter(ClaudeSkillsWriter):
    """`.agents/skills/<name>/SKILL.md`: the folder Codex reads, which Gemini CLI accepts as an alias."""

    name = "agents-skills"
    help = "Agent Skills for Codex and Gemini CLI: .agents/skills/<name>/SKILL.md"
    base = (".agents", "skills")
    hint = (
        "Gemini CLI loads project skills only in a trusted folder (run /trust there). "
        "Codex may list only skill names, so GNOST's skill names say what they are for."
    )


def section_markers(skill: SkillDocument) -> tuple[str, str]:
    """The start and end comments of a skill's section in AGENTS.md."""
    return (
        f"<!-- GNOST:SKILL:{skill.name}:START -->",
        f"<!-- GNOST:SKILL:{skill.name}:END -->",
    )


class AgentsMdWriter(SkillWriter):
    """One marked section per skill in `AGENTS.md`; the rest of the file is the user's."""

    name = "agents-md"
    help = "AGENTS.md: one section per skill between GNOST markers"
    target: tuple[str, ...] = ("AGENTS.md",)

    def _path(self, root: Path) -> Path:
        return root.joinpath(*self.target)

    def files(self, skills: Sequence[SkillDocument], root: Path) -> dict[Path, str]:
        path = self._path(root)
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        for skill in skills:
            start, end = section_markers(skill)
            note = f"<!-- {skill.generated_note} -->"
            body = "\n".join([f"## {skill.title}", "", note, "", *_demote(skill.body)])
            block = f"{start}\n\n{body}\n\n{end}\n"
            updated = replace_block(text, start, end, block)
            if updated is None:
                updated = (text.rstrip() + "\n\n" if text.strip() else "") + block
            text = updated
        return {path: text}

    def installed(self, skill: SkillDocument, root: Path) -> bool:
        path = self._path(root)
        return path.exists() and section_markers(skill)[0] in path.read_text(
            encoding="utf-8"
        )


class CopilotWriter(AgentsMdWriter):
    """`.github/copilot-instructions.md`: one section per skill between GNOST markers."""

    name = "copilot"
    help = "GitHub Copilot: .github/copilot-instructions.md"
    target = (".github", "copilot-instructions.md")


WRITERS: dict[str, type[SkillWriter]] = {
    cls.name: cls
    for cls in (
        ClaudeSkillsWriter,
        ClaudeRulesWriter,
        CursorWriter,
        AgentsSkillsWriter,
        AgentsMdWriter,
        CopilotWriter,
    )
}


WRITER_ALIASES = {"agent-skills": "claude-skills"}  # names that shipped before a rename


def canonical_writer(name: str) -> str:
    """The current name of a writer; `agent-skills` (0.9.0) is the old name of `claude-skills`."""
    return WRITER_ALIASES.get(name, name)


AGENT_WRITERS = {  # the writer each agent reads; Codex and Gemini CLI share `.agents/skills/`
    "claude": "claude-skills",
    "codex": "agents-skills",
    "gemini": "agents-skills",
    "cursor": "cursor",
}


def writer_for(name: str) -> str | None:
    """The writer a config name stands for (an agent or a writer), or None when it is unknown."""
    name = canonical_writer(name.strip().lower())
    name = AGENT_WRITERS.get(name, name)
    return name if name in WRITERS else None


def valid_writer_names() -> list[str]:
    """Every name `[skill] writers` accepts: agents and writers, sorted."""
    return sorted({*AGENT_WRITERS, *WRITERS, *WRITER_ALIASES})


def publish(
    skills: Sequence[SkillDocument],
    writer_names: Sequence[str],
    root: Path,
    dry_run: bool = False,
) -> list[WriteResult]:
    """Run the named writers over the skills and collect what they did."""
    results: list[WriteResult] = []
    for name in writer_names:
        results.extend(WRITERS[canonical_writer(name)]().write(skills, root, dry_run))
    return results


def hints(writer_names: Sequence[str]) -> list[str]:
    """The notes of the named writers, without repeats."""
    found = (WRITERS[canonical_writer(name)].hint for name in writer_names)
    return list(dict.fromkeys(hint for hint in found if hint))


def refresh_installed(skill: SkillDocument, root: Path) -> list[WriteResult]:
    """Rewrite the skill wherever a writer already put it; writes nothing new elsewhere."""
    results: list[WriteResult] = []
    for cls in WRITERS.values():
        writer = cls()
        if writer.installed(skill, root):
            results.extend(writer.write([skill], root))
    return results
