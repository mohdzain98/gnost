"""Errors of the agent package."""

from __future__ import annotations


class AgentError(Exception):
    """The agent is missing, failed, timed out, or answered with something GNOST refuses."""
