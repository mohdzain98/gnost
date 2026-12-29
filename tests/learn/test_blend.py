"""The "blend" role: a repository you follow is merged into your own style."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from gnost.cli.commands import learn as learn_command
from gnost.cli.commands.learn import LearnOptions
from gnost.learn import ProfileStore, StyleRule, StyleRules, learned_rules
from gnost.skills import StyleSkill

SNAKE = '"""A."""\n\n\ndef total_price(items: list[int]) -> int:\n    """Add."""\n    return sum(items)\n'
CAMEL = '"""A."""\n\n\ndef totalPrice(items: list[int]) -> int:\n    """Add."""\n    return sum(items)\n'
SCHEMA = json.loads(Path("gnost/schemas/style-profile.schema.json").read_text())


@pytest.fixture(autouse=True)
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A learn home and a user home inside tmp_path, so tests never touch the real ones."""
    user_home = tmp_path / "userhome"
    user_home.mkdir()
    monkeypatch.setenv("GNOST_LEARN_DIR", str(tmp_path / "learnhome"))
    monkeypatch.setenv("HOME", str(user_home))
    monkeypatch.setenv("USERPROFILE", str(user_home))
    monkeypatch.setenv("GNOST_NO_UPDATE_CHECK", "1")
    return user_home


def repo(root: Path, source: str, files: int = 25) -> Path:
    root.mkdir()
    for index in range(files):
        (root / f"mod{index}.py").write_text(source, encoding="utf-8")
    return root


def roles() -> dict[str, str]:
    return {p.name: p.role for p in ProfileStore().load().profiles}


class TestLearnBlend:
    def test_blend_keeps_the_repository_as_one_you_follow(self, tmp_path: Path) -> None:
        learn_command.run(
            str(repo(tmp_path / "admired", SNAKE)), LearnOptions(blend=True)
        )
        assert roles() == {"admired": "blend"}

    def test_a_name_can_go_with_it(self, tmp_path: Path) -> None:
        learn_command.run(
            str(repo(tmp_path / "x", SNAKE)), LearnOptions(name="flask", blend=True)
        )
        assert roles() == {"flask": "blend"}

    def test_learning_again_without_blend_changes_the_role(
        self, tmp_path: Path
    ) -> None:
        folder = repo(tmp_path / "x", SNAKE)
        learn_command.run(str(folder), LearnOptions(blend=True))
        learn_command.run(str(folder))
        assert roles() == {"x": "me"}

    def test_the_schema_allows_the_role(self) -> None:
        assert "blend" in SCHEMA["properties"]["role"]["enum"]

    def test_list_shows_the_role(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        learn_command.run(str(repo(tmp_path / "x", SNAKE)), LearnOptions(blend=True))
        capsys.readouterr()
        learn_command.run(".", LearnOptions(list_only=True))
        assert "blend" in capsys.readouterr().out


class TestBlendInTheStyle:
    def test_a_followed_repository_adds_to_your_rules(self, tmp_path: Path) -> None:
        learn_command.run(str(repo(tmp_path / "mine", SNAKE, 10)))
        learn_command.run(
            str(repo(tmp_path / "followed", SNAKE, 15)), LearnOptions(blend=True)
        )
        rules = learned_rules()
        assert rules is not None and rules.profiles == 2 and rules.followed == 1
        assert any("snake_case" in r.text for r in rules.rules)  # 20 cases together

    def test_only_followed_repositories_can_make_the_style(
        self, tmp_path: Path
    ) -> None:
        learn_command.run(
            str(repo(tmp_path / "followed", CAMEL)), LearnOptions(blend=True)
        )
        rules = learned_rules()
        assert rules is not None and rules.followed == 1
        assert any("camelCase" in r.text for r in rules.rules)

    def test_a_reference_is_still_left_out(self, tmp_path: Path) -> None:
        learn_command.run(str(repo(tmp_path / "ref", SNAKE)), LearnOptions(name="ref"))
        assert learned_rules() is None

    def test_a_project_learned_as_blend_uses_its_own_style_alone(
        self, tmp_path: Path
    ) -> None:
        mine = repo(tmp_path / "mine", SNAKE)
        followed = repo(tmp_path / "followed", CAMEL)
        learn_command.run(str(mine))
        learn_command.run(str(followed), LearnOptions(blend=True))
        stored = {p.name: p for p in ProfileStore().load().profiles}
        rules = learned_rules(project=stored["followed"].repo_id)
        assert rules is not None and rules.profiles == 1
        assert any("camelCase" in r.text for r in rules.rules)
        assert all("snake_case" not in r.text for r in rules.rules)


def rules_of(profiles: int, followed: int) -> StyleRules:
    return StyleRules(
        rules=(StyleRule("A rule.", 0.95, 100),),
        conflicts=(),
        sizes=(),
        tooling=(),
        left_out=0,
        profiles=profiles,
        followed=followed,
    )


class TestSkillSources:
    def test_it_counts_both_kinds(self) -> None:
        text = "\n".join(StyleSkill(rules_of(4, 2)).build().body)
        assert "from 2 of your repositories and 2 you chose to follow" in text

    def test_only_followed_ones_are_named_as_such(self) -> None:
        text = "\n".join(StyleSkill(rules_of(1, 1)).build().body)
        assert "from 1 repository you chose to follow" in text

    def test_without_followed_ones_it_reads_as_before(self) -> None:
        assert "from 2 repositories." in "\n".join(
            StyleSkill(rules_of(2, 0)).build().body
        )
