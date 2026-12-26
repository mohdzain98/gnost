"""Reading an agent's answer as data: one JSON object, and short plain text that is safe to keep.

An answer is never trusted. These checks refuse anything that is not what was asked for.
"""

from __future__ import annotations

import json
import re

from gnost.agents.model import AgentError

UNSAFE_TEXT = re.compile(r"```|https?://|<[a-zA-Z/!]|[\x00-\x1f\x7f]")
FENCE = re.compile(r"^\s*```(?:json)?\s*\n(.*?)\n\s*```\s*$", re.DOTALL)


def parse_json_object(text: str) -> dict[str, object]:
    """The JSON object in the answer (a fenced block is allowed); raises AgentError otherwise."""
    body = text.strip()
    fenced = FENCE.match(body)
    if fenced:
        body = fenced.group(1)
    try:
        data = json.loads(body)
    except ValueError as error:
        raise AgentError("the answer is not valid JSON") from error
    if not isinstance(data, dict):
        raise AgentError("the answer must be a JSON object")
    return data


def check_text(value: object, label: str, limit: int, known: str = "") -> str:
    """One line of plain text of at most `limit` characters, without code fences, links or markup.

    Markup that already stands in `known` (the line being reworded) is allowed to stay.
    """
    if not isinstance(value, str) or not value.strip():
        raise AgentError(f"{label} must be a non-empty text")
    if len(value) > limit:
        raise AgentError(f"{label} is longer than {limit} characters")
    if any(found not in known for found in UNSAFE_TEXT.findall(value)):
        raise AgentError(
            f"{label} contains code, a link, markup or a control character"
        )
    return value.strip()
