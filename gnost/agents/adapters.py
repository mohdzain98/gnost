"""The agent CLIs GNOST can call: one adapter each, registered by name.

An adapter knows its binary, how to call it headless with no tools, and how to read its answer.
The prompt always goes on stdin, so a long prompt cannot hit the argument limit.
"""

from __future__ import annotations

import json
import shlex
import shutil
import subprocess
from abc import ABC
from dataclasses import dataclass

from gnost.agents.model import AgentError

VERSION_TIMEOUT = (
    10  # seconds; a CLI that cannot print its version in this time is not usable
)


@dataclass(frozen=True)
class AgentInfo:
    """What `detect` found: whether the binary is on PATH and works, and its version."""

    name: str
    found: bool
    version: str
    command: str
    problem: str = ""


class AgentAdapter(ABC):
    """Base: subclasses give the binary, the headless arguments and how to read the answer."""

    name = ""
    binary = ""
    arguments: tuple[str, ...] = ()

    def command(self) -> list[str]:
        """The headless call; the prompt is sent on stdin."""
        return [self.binary, *self.arguments]

    def parse(self, stdout: str) -> str:
        """The model's answer text from what the CLI printed."""
        return stdout.strip()

    def detect(self) -> AgentInfo:
        """Look for the binary and ask it for its version."""
        shown = shlex.join(self.command())
        path = shutil.which(self.binary)
        if path is None:
            return AgentInfo(self.name, False, "", shown)
        try:
            done = subprocess.run(
                [path, "--version"],
                capture_output=True,
                text=True,
                timeout=VERSION_TIMEOUT,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as error:
            return AgentInfo(self.name, False, "", shown, str(error))
        lines = (done.stdout or "").strip().splitlines()
        if done.returncode != 0 or not lines:
            reason = ((done.stderr or "").strip().splitlines() or ["no version"])[0]
            return AgentInfo(self.name, False, "", shown, reason[:120])
        return AgentInfo(self.name, True, lines[0].strip(), shown)


def _json_field(stdout: str, field: str) -> str:
    """The text in one field of a JSON answer; the whole output when it is not JSON."""
    try:
        data = json.loads(stdout)
    except ValueError:
        return stdout.strip()
    value = data.get(field) if isinstance(data, dict) else None
    if not isinstance(value, str):
        raise AgentError(f"the agent's answer has no '{field}' text")
    return value.strip()


class ClaudeAdapter(AgentAdapter):
    """Claude Code: `claude -p` with every tool switched off."""

    name = "claude"
    binary = "claude"
    arguments = (
        "-p",
        "--output-format",
        "json",
        "--tools",
        "",
        "--no-session-persistence",
    )

    def parse(self, stdout: str) -> str:
        return _json_field(stdout, "result")


class CodexAdapter(AgentAdapter):
    """Codex CLI: `codex exec` in a read-only sandbox, prompt from stdin."""

    name = "codex"
    binary = "codex"
    arguments = ("exec", "--sandbox", "read-only", "--skip-git-repo-check", "-")


class GeminiAdapter(AgentAdapter):
    """Gemini CLI: headless, plan mode (read-only), JSON output."""

    name = "gemini"
    binary = "gemini"
    arguments = (
        "--approval-mode",
        "plan",
        "-o",
        "json",
        "-p",
        "Follow the instructions on stdin.",
    )

    def parse(self, stdout: str) -> str:
        return _json_field(stdout, "response")


ADAPTERS: dict[str, type[AgentAdapter]] = {
    cls.name: cls for cls in (ClaudeAdapter, CodexAdapter, GeminiAdapter)
}


def get_adapter(name: str) -> AgentAdapter:
    """The adapter registered under the name; raises AgentError for an unknown one."""
    if name not in ADAPTERS:
        raise AgentError(
            f"unknown agent '{name}' (known: {', '.join(sorted(ADAPTERS))})"
        )
    return ADAPTERS[name]()
