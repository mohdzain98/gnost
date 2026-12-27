"""The chosen agent and the consent to use it, kept in `~/.gnost/config.toml`.

`GNOST_HOME` moves the folder (tests, or a shared machine). The file is written by GNOST only.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from gnost.agents.adapters import AgentAdapter, get_adapter
from gnost.agents.model import AgentError

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover - Python 3.9 and 3.10
    import tomli as tomllib  # type: ignore[no-redef]

HOME_ENV = "GNOST_HOME"


def gnost_home() -> Path:
    """The folder of GNOST's own per-user files."""
    given = os.environ.get(HOME_ENV)
    return Path(given) if given else Path.home() / ".gnost"


@dataclass(frozen=True)
class AgentChoice:
    """The agent the user agreed to use, and when."""

    name: str
    consented: str


class AgentSettings:
    """Reads, saves and clears the chosen agent."""

    def __init__(self, home: Path | None = None) -> None:
        self.path = (home or gnost_home()) / "config.toml"

    def load(self) -> AgentChoice | None:
        """The saved choice, or None when there is none or the file is not readable."""
        try:
            table = tomllib.loads(self.path.read_text(encoding="utf-8")).get(
                "agent", {}
            )
        except (OSError, tomllib.TOMLDecodeError):
            return None
        name, consented = table.get("name"), table.get("consented")
        if isinstance(name, str) and name and isinstance(consented, str):
            return AgentChoice(name, consented)
        return None

    def save(self, name: str) -> AgentChoice:
        """Remember the agent, with today's date as the consent date."""
        if not name.isidentifier():
            raise AgentError(f"not an agent name: {name!r}")
        choice = AgentChoice(name, date.today().isoformat())
        self.path.parent.mkdir(parents=True, exist_ok=True)
        text = f'[agent]\nname = "{choice.name}"\nconsented = "{choice.consented}"\n'
        self.path.write_text(text, encoding="utf-8")
        return choice

    def clear(self) -> bool:
        """Forget the choice; False when there was none."""
        if self.load() is None:
            return False
        self.path.unlink()
        return True

    def resolve(self, requested: str, remote: bool = False) -> AgentAdapter:
        """The agent for `--agent [NAME]` ("" is the saved choice); AgentError when none is usable.

        A remote repository needs the name on every command: its files could instruct the agent.
        """
        if requested:
            adapter = get_adapter(requested)
        elif remote:
            raise AgentError(
                "a remote repository needs --agent NAME on the command every time"
            )
        else:
            choice = self.load()
            if choice is None:
                raise AgentError(
                    "no agent chosen: run `gnost agent use NAME` or pass --agent NAME"
                )
            adapter = get_adapter(choice.name)
        info = adapter.detect()
        if not info.found:
            raise AgentError(
                f"{adapter.name} cannot be used: {info.problem or adapter.binary + ' is not on PATH'}"
            )
        return adapter
