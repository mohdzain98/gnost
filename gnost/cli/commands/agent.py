"""`gnost agent`: list the agent CLIs GNOST can call, choose one after consent, or turn it off.

GNOST ships no model. The chosen agent is the user's own CLI, called read-only with its tools off.
"""

from __future__ import annotations

import sys
from collections.abc import Callable

from gnost.agents import ADAPTERS, AgentError, AgentSettings, get_adapter
from gnost.ci.exit_codes import ExitCode

CONSENT = """GNOST will call your own agent CLI ({name}) when you ask for it (gnost learn --agent,
gnost skill --agent). Before you agree:
  - the agent gets only a prompt: measured counts and a few representative files; its tools are off
    and it runs in an empty folder, so it cannot edit files or run commands;
  - that code is sent to the agent's provider, under your own account and its terms;
  - GNOST checks every answer and writes the files itself; nothing the agent says is run;
  - a remote repository is never sent unless you add --agent {name} to that command.
"""


def run(
    action: str,
    name: str | None = None,
    assume_yes: bool = False,
    ask: Callable[[str], str] = input,
) -> int:
    """Run one agent action (list, use, off); returns an exit code."""
    settings = AgentSettings()
    if action == "list":
        return _list(settings)
    if action == "off":
        removed = settings.clear()
        print("Agent turned off." if removed else "No agent was chosen.")
        return int(ExitCode.OK)
    return _use(settings, name, assume_yes, ask)


def _list(settings: AgentSettings) -> int:
    chosen = settings.load()
    for adapter_name in sorted(ADAPTERS):
        info = get_adapter(adapter_name).detect()
        state = f"found {info.version}" if info.found else "not found"
        mark = "*" if chosen and chosen.name == adapter_name else " "
        extra = f" ({info.problem})" if info.problem else ""
        print(f"{mark} {adapter_name:8} {state}{extra}")
        print(f"    {info.command}")
    print(
        f"Chosen: {chosen.name} (agreed {chosen.consented})"
        if chosen
        else "Chosen: none. Use: gnost agent use NAME"
    )
    return int(ExitCode.OK)


def _use(
    settings: AgentSettings,
    name: str | None,
    assume_yes: bool,
    ask: Callable[[str], str],
) -> int:
    try:
        adapter = get_adapter(name or "")
    except AgentError as exc:
        print(f"gnost: {exc}", file=sys.stderr)
        return int(ExitCode.USAGE)
    info = adapter.detect()
    if not info.found:
        reason = info.problem or f"{adapter.binary} is not on PATH"
        print(f"gnost: {adapter.name} cannot be used: {reason}", file=sys.stderr)
        return int(ExitCode.USAGE)
    print(CONSENT.format(name=adapter.name))
    if not assume_yes and ask("Use this agent? [y/N] ").strip().lower() not in (
        "y",
        "yes",
    ):
        print("Nothing saved.")
        return int(ExitCode.USAGE)
    choice = settings.save(adapter.name)
    print(
        f"Saved: {choice.name} (agreed {choice.consented}). Turn it off with: gnost agent off"
    )
    return int(ExitCode.OK)
