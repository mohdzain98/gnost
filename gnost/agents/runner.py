"""Run an agent adapter once: a prompt in, the answer text out.

The agent runs in an empty temporary folder with its tools off, so it can see only the prompt.
"""

from __future__ import annotations

import subprocess
import tempfile

from gnost.agents.adapters import AgentAdapter
from gnost.agents.model import AgentError

DEFAULT_TIMEOUT = 120  # seconds per call


class AgentRunner:
    """Calls one agent CLI headless and returns its parsed answer."""

    def __init__(self, adapter: AgentAdapter, timeout: int = DEFAULT_TIMEOUT) -> None:
        self.adapter = adapter
        self.timeout = timeout

    def ask(self, prompt: str) -> str:
        """The agent's answer; raises AgentError when it is missing, fails or runs too long."""
        with tempfile.TemporaryDirectory(prefix="gnost-agent-") as folder:
            try:
                done = subprocess.run(
                    self.adapter.command(),
                    input=prompt,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout,
                    cwd=folder,
                    check=False,
                )
            except FileNotFoundError as error:
                raise AgentError(
                    f"{self.adapter.binary} was not found on PATH"
                ) from error
            except subprocess.TimeoutExpired as error:
                raise AgentError(
                    f"{self.adapter.name} did not answer within {self.timeout} seconds"
                ) from error
            except OSError as error:
                raise AgentError(
                    f"could not start {self.adapter.binary}: {error}"
                ) from error
        if done.returncode != 0:
            tail = ((done.stderr or "").strip().splitlines() or ["no message"])[-1]
            raise AgentError(
                f"{self.adapter.name} failed (exit {done.returncode}): {tail[:200]}"
            )
        return self.adapter.parse(done.stdout)
