"""Better wording for a skill, from the user's own agent, with every measured fact kept.

The agent may reword a line, never add, drop or reorder one. Headings, blank lines and the
precedence line stay as they are, and every number and `code` span of a line must survive in it.
Anything else is refused and the generated wording is kept.
"""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from dataclasses import replace

from gnost.agents import AgentError, AgentRunner
from gnost.agents.answer import check_text, parse_json_object
from gnost.skills.model import MAX_BODY_LINES, SkillDocument

PRECEDENCE = "Precedence:"
FACTS = re.compile(
    r"`[^`]+`|[\w./-]+\.py:\d+|\d[\d,.]*%?"
)  # code spans, file:line, numbers
GROWTH = 60  # a line may grow by this many characters, or double
MAX_LINE = 400


def validate_rewrite(original: Sequence[str], answer: str) -> tuple[str, ...]:
    """The reworded lines; raises AgentError when anything measured or structural changed."""
    lines = parse_json_object(answer).get("lines")
    if not isinstance(lines, list) or len(lines) != len(original):
        raise AgentError(f"lines must be a list of exactly {len(original)} lines")
    if len(lines) > MAX_BODY_LINES:
        raise AgentError(f"a skill body is at most {MAX_BODY_LINES} lines")
    return tuple(
        _line(old, new, n) for n, (old, new) in enumerate(zip(original, lines), 1)
    )


def _line(old: str, new: object, number: int) -> str:
    """One checked line: the same kind as `old`, with all of its facts."""
    label = f"line {number}"
    if not old.strip():
        if new != old:
            raise AgentError(f"{label} must stay blank")
        return old
    if old.startswith("#") or PRECEDENCE in old:
        if new != old:
            raise AgentError(f"{label} must stay as it is")
        return old
    limit = min(MAX_LINE, max(len(old) * 2, len(old) + GROWTH))
    text = check_text(new, label, limit, known=old)
    if old.startswith("- ") != text.startswith("- "):
        raise AgentError(f"{label} must keep its list marker")
    missing = [fact for fact in FACTS.findall(old) if fact not in text]
    if missing:
        raise AgentError(f"{label} lost {missing[0]}")
    return text


class SkillRewriter:
    """Asks an agent to reword one skill body and checks the answer."""

    def __init__(self, runner: AgentRunner) -> None:
        self.runner = runner

    def reword(self, skill: SkillDocument) -> SkillDocument:
        """The skill with reworded lines; raises AgentError when the answer is refused."""
        answer = self.runner.ask(_prompt(skill.body))
        return replace(skill, body=validate_rewrite(skill.body, answer))


def _prompt(body: Sequence[str]) -> str:
    return (
        "Reword the lines of this coding-agent skill so each reads clearly and briefly.\n"
        "Rules: return the same number of lines in the same order; keep blank lines, headings\n"
        "(# lines) and any line with 'Precedence:' exactly; keep every number and `code` span of a\n"
        "line in that line; keep list markers; plain text only, no links, no code blocks.\n"
        'Answer with one JSON object and nothing else: {"lines": [ ... ]}.\n\n'
        + json.dumps({"lines": list(body)}, ensure_ascii=False, indent=1)
        + "\n"
    )
