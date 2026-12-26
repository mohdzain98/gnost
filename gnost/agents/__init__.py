"""Bring your own agent: call the user's own agent CLI, read-only, after their consent.

GNOST ships no model and no API key. An adapter per CLI, a runner that sends one prompt, and the
saved choice with its consent date.
"""

from gnost.agents.adapters import (
    ADAPTERS,
    AgentAdapter,
    AgentInfo,
    ClaudeAdapter,
    CodexAdapter,
    GeminiAdapter,
    get_adapter,
)
from gnost.agents.model import AgentError
from gnost.agents.runner import DEFAULT_TIMEOUT, AgentRunner
from gnost.agents.settings import AgentChoice, AgentSettings, gnost_home

__all__ = [
    "ADAPTERS",
    "DEFAULT_TIMEOUT",
    "AgentAdapter",
    "AgentChoice",
    "AgentError",
    "AgentInfo",
    "AgentRunner",
    "AgentSettings",
    "ClaudeAdapter",
    "CodexAdapter",
    "GeminiAdapter",
    "get_adapter",
    "gnost_home",
]
