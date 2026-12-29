"""Skills: short, generated instructions that coding agents read before they write code.

`QualitySkill`, `ProjectSkill`, `StyleSkill` and `UiSkill` build a `SkillDocument`; a `SkillWriter` per agent puts it where that agent
looks; `publish` runs the chosen writers.
"""

from gnost.skills.conventions import OwnRule, find_own_rules
from gnost.skills.generators import (
    ALL,
    GENERATORS,
    KINDS,
    build_skills,
    read_findings,
    read_insights,
)
from gnost.skills.model import MAX_BODY_LINES, SkillContext, SkillDocument, SkillError
from gnost.skills.project import ProjectSkill
from gnost.skills.quality import QualitySkill
from gnost.skills.reword import SkillRewriter, validate_rewrite
from gnost.skills.style import StyleSkill
from gnost.skills.ui import UiSkill
from gnost.skills.writers import (
    AGENT_WRITERS,
    WRITER_ALIASES,
    WRITERS,
    SkillWriter,
    WriteResult,
    canonical_writer,
    hints,
    publish,
    refresh_installed,
    valid_writer_names,
    writer_for,
)

__all__ = [
    "ALL",
    "GENERATORS",
    "KINDS",
    "MAX_BODY_LINES",
    "OwnRule",
    "WRITERS",
    "WRITER_ALIASES",
    "ProjectSkill",
    "QualitySkill",
    "SkillContext",
    "SkillDocument",
    "SkillError",
    "SkillRewriter",
    "SkillWriter",
    "StyleSkill",
    "UiSkill",
    "WriteResult",
    "build_skills",
    "canonical_writer",
    "valid_writer_names",
    "writer_for",
    "AGENT_WRITERS",
    "find_own_rules",
    "hints",
    "publish",
    "validate_rewrite",
    "refresh_installed",
    "read_findings",
    "read_insights",
]
