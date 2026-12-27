"""What the style skill takes from the profiles: only this project's patterns and libraries."""

from __future__ import annotations

from pathlib import Path

from gnost.facts import StyleCounts
from gnost.learn import (
    AgentPattern,
    Evidence,
    ProfileStore,
    StyleProfile,
    learned_rules,
    repo_id,
)

HTTP = {"libs.http": {"httpx": 8}}
CLI = {"libs.cli": {"argparse": 9}}
NAMING = {"naming.function": {"snake": 40}}


def learned(
    store: ProfileStore, name: str, groups: dict[str, dict[str, int]], pattern: str
) -> str:
    """Save a profile of a repository called `name`; returns its id."""
    found = repo_id(f"https://github.com/me/{name}")
    store.save(
        StyleProfile(
            name,
            "me",
            found,
            20,
            10.0,
            StyleCounts({**NAMING, **groups}),
            {},
            "2026-12-26",
            (AgentPattern(pattern, "design", (Evidence(f"{name}.py", 1),)),),
        )
    )
    return found


def two_repositories(tmp_path: Path) -> tuple[ProfileStore, str, str]:
    store = ProfileStore(tmp_path)
    web = learned(store, "web", HTTP, "Handlers stay thin in the web project.")
    tool = learned(store, "tool", CLI, "Commands are small classes in the tool.")
    return store, web, tool


def test_only_the_projects_own_patterns_are_used(tmp_path: Path) -> None:
    store, web, _ = two_repositories(tmp_path)
    rules = learned_rules(store, web)
    assert rules is not None
    assert [p.text for p in rules.patterns] == [
        "Handlers stay thin in the web project."
    ]


def test_a_library_the_project_does_not_use_is_left_out(tmp_path: Path) -> None:
    store, web, _ = two_repositories(tmp_path)
    rules = learned_rules(store, web)
    assert rules is not None
    texts = [r.text for r in rules.rules]
    assert "For http, use httpx." in texts and "For cli, use argparse." not in texts


def test_a_personal_skill_has_no_patterns_and_keeps_every_library(
    tmp_path: Path,
) -> None:
    store, _, _ = two_repositories(tmp_path)
    rules = learned_rules(store)
    assert rules is not None and rules.patterns == ()
    texts = [r.text for r in rules.rules]
    assert "For http, use httpx." in texts and "For cli, use argparse." in texts


def test_a_project_that_was_not_learned_gets_no_patterns(tmp_path: Path) -> None:
    store, _, _ = two_repositories(tmp_path)
    rules = learned_rules(store, repo_id("https://github.com/me/other"))
    assert rules is not None and rules.patterns == ()


def test_nothing_learned_gives_none(tmp_path: Path) -> None:
    assert learned_rules(ProfileStore(tmp_path)) is None


def test_the_projects_own_tooling_is_used_when_the_profiles_disagree(
    tmp_path: Path,
) -> None:
    store, web, _ = two_repositories(tmp_path)
    assert learned_rules(store, web).tooling == ()  # no tooling in either profile
    own = {"line_length": "100", "formatter": "black"}
    rules = learned_rules(store, web, own)
    assert rules is not None
    assert rules.tooling == ("Keep lines to 100 characters (black).",)


def test_a_personal_skill_has_no_project_tooling(tmp_path: Path) -> None:
    store, _, _ = two_repositories(tmp_path)
    rules = learned_rules(store)
    assert rules is not None and rules.tooling == ()
