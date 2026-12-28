"""`gnost learn`, what it reads from a repository, and the style skill built from the result."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from gnost.cli.commands import learn as learn_command
from gnost.cli.commands.learn import LearnOptions
from gnost.cli.commands import skill as skill_command
from gnost.learn import (
    AgentPattern,
    Evidence,
    ProfileStore,
    StyleProfile,
    StyleRule,
    StyleRules,
    learned_rules,
    read_counts,
    read_score,
    repo_id,
)
from gnost.skills import MAX_BODY_LINES, SkillError, StyleSkill, build_skills
from gnost.skills.model import SkillContext

MODULE = '''"""A module."""

from __future__ import annotations


def total_price(items: list[int], rate: float) -> float:
    """Add the prices."""
    return sum(items) * rate


class CartLine:
    """One line."""

    SECRET_MARKER = "do-not-leak-this-text"
'''


@pytest.fixture(autouse=True)
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A learn home and a user home inside tmp_path, so tests never touch the real ones."""
    learn_home = tmp_path / "learnhome"
    user_home = tmp_path / "userhome"
    user_home.mkdir()
    monkeypatch.setenv("GNOST_LEARN_DIR", str(learn_home))
    monkeypatch.setenv("HOME", str(user_home))
    monkeypatch.setenv("USERPROFILE", str(user_home))  # Path.home() on Windows
    monkeypatch.setenv("GNOST_NO_UPDATE_CHECK", "1")
    return user_home


def repo(root: Path, files: int = 25) -> Path:
    root.mkdir()
    for index in range(files):
        (root / f"mod{index}.py").write_text(MODULE, encoding="utf-8")
    return root


def profiles() -> list[StyleProfile]:
    return list(ProfileStore().load().profiles)


class TestReadCounts:
    def test_it_sums_the_files_and_counts_them(self, tmp_path: Path) -> None:
        root = repo(tmp_path / "p", files=3)
        counts, used = read_counts([str(p) for p in sorted(root.glob("*.py"))], root)
        assert used == 3
        assert counts.groups["naming.function"] == {"snake": 3}

    def test_gitignored_and_broken_files_are_left_out(self, tmp_path: Path) -> None:
        root = repo(tmp_path / "p", files=2)
        (root / "build").mkdir()
        (root / "build" / "copy.py").write_text(MODULE, encoding="utf-8")
        (root / ".gitignore").write_text("build/\n", encoding="utf-8")
        (root / "broken.py").write_text("def (:\n", encoding="utf-8")
        files = [str(p) for p in root.rglob("*.py")]
        _, used = read_counts(files, root)
        assert used == 2


class TestReadScore:
    def write(self, root: Path, summary: dict[str, object]) -> None:
        out = root / ".gnost" / "analysis"
        out.mkdir(parents=True)
        (out / "analysis.json").write_text(json.dumps({"summary": summary}))

    def test_no_report_is_none(self, tmp_path: Path) -> None:
        assert read_score(tmp_path) is None

    def test_it_reads_the_final_score(self, tmp_path: Path) -> None:
        self.write(tmp_path, {"final_score": 8.5})
        assert read_score(tmp_path) == 8.5

    @pytest.mark.parametrize("bad", [11, -1, "9", True, None])
    def test_a_value_that_is_not_a_score_is_none(
        self, tmp_path: Path, bad: object
    ) -> None:
        self.write(tmp_path, {"final_score": bad})
        assert read_score(tmp_path) is None


class TestLearnCommand:
    def test_a_local_repository_is_your_own_profile_named_by_its_folder(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert learn_command.run(str(repo(tmp_path / "a"))) == 0
        (found,) = profiles()
        assert (found.name, found.role, found.files) == ("a", "me", 25)
        assert "Learned 25 Python files as 'a'" in capsys.readouterr().out

    def test_as_makes_it_a_reference(self, tmp_path: Path) -> None:
        learn_command.run(str(repo(tmp_path / "a")), LearnOptions(name="flask"))
        (found,) = profiles()
        assert (found.name, found.role) == ("flask", "reference")

    def test_a_remote_repository_is_named_by_its_slug_and_unscored(
        self, tmp_path: Path
    ) -> None:
        url = "https://github.com/pallets/flask"
        learn_command.run(
            str(repo(tmp_path / "a")),
            LearnOptions(remote=True, source=url, slug="pallets-flask"),
        )
        (found,) = profiles()
        assert (found.name, found.role, found.score) == (
            "pallets-flask",
            "reference",
            None,
        )
        assert found.repo_id == repo_id(url)

    def test_learning_twice_keeps_one_profile(self, tmp_path: Path) -> None:
        root = repo(tmp_path / "a")
        learn_command.run(str(root))
        learn_command.run(str(root))
        assert len(profiles()) == 1

    def test_the_score_of_the_last_analysis_is_kept(self, tmp_path: Path) -> None:
        root = repo(tmp_path / "a")
        out = root / ".gnost" / "analysis"
        out.mkdir(parents=True)
        (out / "analysis.json").write_text('{"summary": {"final_score": 7.0}}')
        learn_command.run(str(root))
        assert profiles()[0].score == 7.0

    def test_no_source_text_reaches_the_profile(self, tmp_path: Path) -> None:
        learn_command.run(str(repo(tmp_path / "a")))
        stored = "".join(
            p.read_text() for p in (tmp_path / "learnhome").rglob("*.json")
        )
        assert "do-not-leak-this-text" not in stored
        assert "total_price" not in stored

    def test_a_folder_without_python_files_is_a_usage_error(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        empty = tmp_path / "empty"
        empty.mkdir()
        assert learn_command.run(str(empty)) == 2
        assert "no Python, JavaScript or TypeScript files" in capsys.readouterr().err

    def test_a_missing_folder_is_a_usage_error(self, tmp_path: Path) -> None:
        assert learn_command.run(str(tmp_path / "nope")) == 2

    def test_list_and_forget(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        learn_command.run(str(repo(tmp_path / "a")))
        capsys.readouterr()
        assert learn_command.run(options=LearnOptions(list_only=True)) == 0
        assert "a " in capsys.readouterr().out
        assert learn_command.run(options=LearnOptions(forget="a")) == 0
        assert profiles() == []
        assert learn_command.run(options=LearnOptions(forget="a")) == 2

    def with_patterns(self, tmp_path: Path) -> None:
        """Learn a repository called `a` and give it two agent patterns."""
        learn_command.run(str(repo(tmp_path / "a")))
        (profile,) = profiles()
        found = (
            AgentPattern("Handlers stay thin.", "design", (Evidence("a.py", 3),)),
            AgentPattern(
                "Errors carry a code.", "error-handling", (Evidence("b.py", 9),)
            ),
        )
        ProfileStore().save(replace(profile, patterns=found))

    def test_patterns_are_shown_with_numbers_and_evidence(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self.with_patterns(tmp_path)
        capsys.readouterr()
        assert learn_command.run(options=LearnOptions(patterns="a")) == 0
        out = capsys.readouterr().out
        assert "1. [design] Handlers stay thin." in out and "a.py:3" in out
        assert "2. [error-handling] Errors carry a code." in out

    def test_one_pattern_can_be_removed_by_its_number(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self.with_patterns(tmp_path)
        assert learn_command.run(options=LearnOptions(patterns="a", remove=1)) == 0
        assert "Removed pattern 1: Handlers stay thin." in capsys.readouterr().out
        assert [p.text for p in profiles()[0].patterns] == ["Errors carry a code."]
        assert profiles()[0].counts.groups  # the counts are untouched

    def test_a_number_that_does_not_exist_changes_nothing(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self.with_patterns(tmp_path)
        assert learn_command.run(options=LearnOptions(patterns="a", remove=3)) == 2
        assert "there is no number 3" in capsys.readouterr().err
        assert len(profiles()[0].patterns) == 2

    def test_patterns_of_an_unknown_profile_is_a_usage_error(self) -> None:
        assert learn_command.run(options=LearnOptions(patterns="nope")) == 2

    def test_list_says_when_nothing_was_learned(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        learn_command.run(options=LearnOptions(list_only=True))
        assert "Nothing learned yet" in capsys.readouterr().out


class TestLearnedRules:
    def test_nothing_learned_is_none(self) -> None:
        assert learned_rules() is None

    def test_references_do_not_count_as_your_style(self, tmp_path: Path) -> None:
        learn_command.run(str(repo(tmp_path / "a")), LearnOptions(name="flask"))
        assert learned_rules() is None

    def test_your_repositories_give_rules(self, tmp_path: Path) -> None:
        learn_command.run(str(repo(tmp_path / "a")))
        rules = learned_rules()
        assert rules is not None and rules.profiles == 1
        assert any("snake_case" in r.text for r in rules.rules)


def rules_of(count: int, **kwargs: tuple[str, ...]) -> StyleRules:
    return StyleRules(
        rules=tuple(
            StyleRule(f"Rule number {n}.", 0.95, 100 + n) for n in range(count)
        ),
        conflicts=kwargs.get("conflicts", ()),  # type: ignore[arg-type]
        sizes=kwargs.get("sizes", ()),
        tooling=kwargs.get("tooling", ()),
        left_out=0,
        profiles=2,
    )


class TestStyleSkill:
    def test_a_rule_carries_its_evidence(self) -> None:
        document = StyleSkill(rules_of(1)).build()
        assert "- Rule number 0. (95% of 100)" in document.body
        assert document.name == "gnost-style"
        assert document.paths == ("**/*.py",)

    def test_it_says_where_it_was_learned_from(self) -> None:
        assert "from 2 repositories" in "\n".join(StyleSkill(rules_of(1)).build().body)

    def test_many_rules_stay_within_the_body_and_the_rest_go_to_the_reference(
        self,
    ) -> None:
        document = StyleSkill(rules_of(80, sizes=("Functions are short.",))).build()
        assert len(document.body) <= MAX_BODY_LINES
        assert any("Rule number 79." in line for line in document.reference)
        assert all("Rule number 79." not in line for line in document.body)

    def test_conflicts_are_listed_apart_and_quality_wins(self) -> None:
        conflict = StyleRule("You often use `print`. Use logging.", 0.9, 40)
        document = StyleSkill(rules_of(1, conflicts=(conflict,))).build()
        text = "\n".join(document.body)
        assert "(quality wins)" in text
        assert "You often use `print`." in text

    def test_nothing_clear_is_an_error(self) -> None:
        with pytest.raises(SkillError, match="no clear conventions"):
            StyleSkill(rules_of(0)).build()


class TestStyleThroughTheSkillCommand:
    def project(self, root: Path) -> Path:
        return repo(root, files=2)

    def test_all_leaves_your_personal_style_out(self, tmp_path: Path) -> None:
        learn_command.run(str(repo(tmp_path / "a")))
        context = SkillContext(("python",), style=learned_rules())
        skills, _ = build_skills("all", context)
        assert "gnost-style" not in [s.name for s in skills]

    def test_asking_by_name_writes_it_in_the_project(self, tmp_path: Path) -> None:
        learn_command.run(str(repo(tmp_path / "a")))
        target = self.project(tmp_path / "t")
        assert skill_command.run(str(target), kind="style") == 0
        assert (target / ".claude/skills/gnost-style/SKILL.md").is_file()

    def test_the_tooling_comes_from_the_projects_own_config(
        self, tmp_path: Path
    ) -> None:
        learn_command.run(str(repo(tmp_path / "a")))
        target = self.project(tmp_path / "t")
        (target / "pyproject.toml").write_text(
            "[tool.black]\nline-length = 100\n", encoding="utf-8"
        )
        assert skill_command.run(str(target), kind="style") == 0
        text = (target / ".claude/skills/gnost-style/SKILL.md").read_text(
            encoding="utf-8"
        )
        assert "## Tooling" in text and "Keep lines to 100 characters (black)." in text

    def test_without_anything_learned_it_is_a_usage_error(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert skill_command.run(str(self.project(tmp_path / "t")), kind="style") == 2
        assert "gnost learn" in capsys.readouterr().err

    def test_user_writes_to_the_home_folder_only(
        self, tmp_path: Path, home: Path
    ) -> None:
        learn_command.run(str(repo(tmp_path / "a")))
        before = {p for p in tmp_path.rglob("*")}
        assert skill_command.run(".", kind="style", user=True) == 0
        assert (home / ".claude/skills/gnost-style/SKILL.md").is_file()
        added = {p for p in tmp_path.rglob("*")} - before
        assert all(home in p.parents or p == home for p in added)

    def test_user_can_write_claude_rules(self, tmp_path: Path, home: Path) -> None:
        learn_command.run(str(repo(tmp_path / "a")))
        assert skill_command.run(".", "style", ["claude-rules"], user=True) == 0
        assert (home / ".claude/rules/gnost-style.md").is_file()

    @pytest.mark.parametrize(
        ("kind", "writers"),
        [("quality", []), ("all", []), ("style", ["cursor"]), ("style", ["agents-md"])],
    )
    def test_user_is_refused_for_anything_else(
        self,
        tmp_path: Path,
        home: Path,
        kind: str,
        writers: list[str],
    ) -> None:
        learn_command.run(str(repo(tmp_path / "a")))
        assert skill_command.run(".", kind, writers, user=True) == 2
        assert list(home.rglob("*")) == []


class TestConfiguredAgent:
    """`[learn] agent = true` switches on the agent you already chose; it never names one."""

    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        root = repo(tmp_path / "proj")
        (root / ".git").mkdir()
        (root / ".gnost.toml").write_text("[learn]\nagent = true\n", encoding="utf-8")
        return root

    def test_it_uses_the_saved_agent_and_says_so(
        self, project: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        from gnost.agents import AgentSettings

        AgentSettings().save("claude")
        agent = learn_command._configured_agent(project)
        assert agent == ""  # the saved choice, resolved later
        assert "using claude (from .gnost.toml)" in capsys.readouterr().out

    def test_without_a_saved_choice_it_learns_without_an_agent(
        self, project: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert learn_command._configured_agent(project) is None
        assert "gnost agent use" in capsys.readouterr().err

    def test_the_default_is_no_agent(self, tmp_path: Path) -> None:
        from gnost.agents import AgentSettings

        AgentSettings().save("claude")
        root = repo(tmp_path / "plain")
        assert learn_command._configured_agent(root) is None

    def test_no_agent_skips_the_file(
        self, project: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        from gnost.agents import AgentSettings

        AgentSettings().save("claude")
        assert learn_command.run(str(project), LearnOptions(no_agent=True)) == 0
        assert "using claude" not in capsys.readouterr().out

    def test_a_name_instead_of_true_is_an_error(self, project: Path) -> None:
        from gnost.config.settings import ConfigError, load_config

        (project / ".gnost.toml").write_text(
            '[learn]\nagent = "claude"\n', encoding="utf-8"
        )
        with pytest.raises(ConfigError, match="learn.agent"):
            load_config(str(project))

    def test_a_remote_repository_ignores_the_file(self, project: Path) -> None:
        from gnost.agents import AgentSettings

        AgentSettings().save("claude")
        options = LearnOptions(remote=True, dry_run=True)
        assert learn_command.run(str(project), options) == 2  # --dry-run needs --agent
