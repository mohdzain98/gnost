"""Skills: the quality skill's content, each writer's files, and the `gnost skill` command.

Golden files for the writers use a fixed sample skill, so a rule change never moves them.
Regenerate with: UPDATE_SNAPSHOTS=1 pytest tests/skills/test_skills.py
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from gnost.analysis.analyzers import RobustnessAnalyzer
from gnost.analysis.core.models import SeverityLevel
from gnost.analysis.languages import AnalysisLanguages
from gnost.analysis.rules import RuleSettings, default_registry
from gnost.cli.commands import skill as skill_command
from gnost.cli.commands.onboard import run as onboard
from gnost.core.architecture import ArchitectureSettings, ForbiddenImportRule
from gnost.skills import (
    canonical_writer,
    OwnRule,
    MAX_BODY_LINES,
    WRITERS,
    ProjectSkill,
    QualitySkill,
    SkillContext,
    SkillDocument,
    SkillError,
    build_skills,
    hints,
    publish,
    read_findings,
    refresh_installed,
    read_insights,
)
from gnost.skills.quality import HIGH_MYPY_CODES
from gnost.skills.writers import AgentsMdWriter, section_markers
from gnost.utils.markers import replace_block

GOLDEN = Path(__file__).resolve().parents[1] / "snapshots" / "skills"
SAMPLE = SkillDocument(
    name="gnost-sample",
    title="Sample skill",
    description="A fixed skill for the writer snapshots.",
    refresh="gnost skill --kind sample",
    body=("First line.", "", "## Section", "- a rule"),
    reference=("# In full", "", "- every rule"),
    paths=("**/*.py", "**/*.js"),
)
ALWAYS = SkillDocument(
    name="gnost-always",
    title="Always on",
    description="Applies to every file.",
    refresh="gnost skill",
    body=("Short.",),
)


INSIGHTS = {
    "project": {"name": "shop", "languages": {"python": 12}, "framework": "FastAPI"},
    "quickstart": {
        "install": [
            {"text": "Python >=3.9", "source": "pyproject.toml", "command": False},
            {"text": "pip install -e .", "source": "pyproject.toml", "command": True},
        ],
        "test": [{"text": "pytest", "source": "pyproject.toml", "command": True}],
    },
    "entry_points": [
        {"file": "shop/main.py", "reason": "FastAPI app", "priority": "primary"}
    ],
    "routes": [{"method": "GET", "path": "/", "file": "shop/main.py", "line": 3}],
    "hotspots": [{"file": "shop/db.py", "fan_in": 9, "fan_out": 1}],
    "caution_areas": [{"path": "shop/pay.py", "description": "complexity 40"}],
}
ARCHITECTURE = ArchitectureSettings(
    forbidden=(ForbiddenImportRule("no-db-in-api", ("api",), ("db",)),),
    layers=("api", "core", "db"),
)


def build(languages: list[str] | None = None, **kwargs) -> SkillDocument:
    return QualitySkill(languages, **kwargs).build()


class TestSkillDocument:
    def test_a_body_over_the_cap_is_refused(self) -> None:
        with pytest.raises(ValueError, match="maximum 60"):
            SkillDocument("n", "t", "d", "r", body=("x",) * (MAX_BODY_LINES + 1))

    def test_says_how_to_refresh_it(self) -> None:
        assert "gnost skill --kind sample" in SAMPLE.generated_note


class TestQualitySkill:
    def test_stays_under_the_line_cap_with_every_language(self) -> None:
        assert len(build().body) <= MAX_BODY_LINES

    def test_every_rule_it_names_exists_in_the_registry(self) -> None:
        registry = default_registry()
        known = {i for ids in registry.ids_by_language().values() for i in ids}
        skill = build()
        named = {
            line.split()[1]
            for line in skill.body + skill.reference
            if line.startswith("- ")
        }
        rule_ids = {n for n in named if n.isupper() and "-" in n}
        assert rule_ids and rule_ids <= known

    def test_the_reference_lists_every_rule_of_the_languages(self) -> None:
        skill = build(["java"])
        ids = default_registry().ids_by_language()["java"]
        assert all(any(f"- {i} " in line for line in skill.reference) for i in ids)

    def test_the_costliest_rules_come_first(self) -> None:
        lines = [line for line in build(["java"]).body if line.startswith("- ROB")]
        assert "[high]" in lines[0]

    def test_python_high_codes_match_the_robustness_analyzer(self) -> None:
        mapping = RobustnessAnalyzer()._get_mypy_severity_mapping
        assert all(mapping(code) == SeverityLevel.HIGH for code in HIGH_MYPY_CODES)

    def test_limits_follow_the_settings(self) -> None:
        skill = build(["java"], settings=RuleSettings(max_function_lines=100))
        assert any("Functions up to 100 lines" in line for line in skill.body)

    def test_the_loop_checks_once_per_task_and_says_what_to_do_without_gnost(
        self,
    ) -> None:
        loop = "\n".join(build(["python"]).body)
        assert (
            "When the task is done, call `gnost_check` (MCP) once on each file" in loop
        )
        assert "after editing a file" not in loop.lower()
        assert "No GNOST tools here? Skip the loop; fix mypy errors" in loop

    def test_full_is_advised_only_when_type_errors_cost_the_most(self) -> None:
        mypy = {
            "rule_id": "arg-type",
            "severity": "high",
            "extra_data": {"mypy_level": "error"},
        }
        style = {"rule_id": "D103", "severity": "low"}
        typed = "\n".join(build(["python"], findings=[mypy]).body)
        plain = "\n".join(build(["python"], findings=[style]).body)
        assert "Use `full`: type errors cost the most here." in typed
        assert "Use `full`" not in plain

    def test_type_ignore_needs_a_reason_instead_of_being_banned(self) -> None:
        text = "\n".join(build(["python"]).body)
        assert "only with a reason in a comment" in text and "do not add" not in text

    def test_the_style_line_goes_when_the_project_has_its_own_rules(self) -> None:
        own = build(["python"], has_own_rules=True)
        assert not any("Docstrings and style (ruff)" in x for x in own.body)
        assert any("Docstrings and style (ruff)" in x for x in own.reference)
        assert any("Docstrings and style (ruff)" in x for x in build(["python"]).body)

    def test_python_only_has_no_limits_section(self) -> None:
        assert not any(line.startswith("## Limits") for line in build(["python"]).body)

    def test_only_the_asked_languages_are_covered(self) -> None:
        skill = build(["python", "cobol"])
        assert skill.paths == ("**/*.py",) and "Python" in skill.description

    def test_the_same_input_gives_the_same_skill(self) -> None:
        assert build() == build()

    def test_names_what_this_project_breaks_most_by_cost(self) -> None:
        findings = [
            {"rule_id": "OBS-A", "severity": "low", "remediation_guidance": "log it"},
            {"rule_id": "OBS-A", "severity": "low", "remediation_guidance": "log it"},
            {
                "rule_id": "MNT-B",
                "severity": "high",
                "remediation_guidance": "split it",
            },
            {"rule_id": None, "title": "D100", "severity": "info"},
        ]
        skill = build(["java"], findings=findings)
        start = skill.body.index(
            "## Costing the most in this project (last `gnost analyze`)"
        )
        assert skill.body[start + 1 : start + 4] == (
            "- MNT-B: 1 findings (weight 0.6). split it",
            "- OBS-A: 2 findings (weight 0.2). log it",
            "- D100: 1 findings (weight 0.1).",
        )

    def test_a_missing_environment_is_not_a_cost_of_the_code(self) -> None:
        findings = [
            {"rule_id": "import-not-found", "severity": "high"},
            {"rule_id": "import-untyped", "severity": "high"},
            {"rule_id": "MNT-B", "severity": "low"},
        ]
        text = "\n".join(build(findings=findings).body)
        assert "MNT-B" in text and "import-not-found" not in text
        assert "import-untyped" not in text

    def test_the_project_section_is_cut_and_keeps_the_line_cap(self) -> None:
        findings = [{"rule_id": f"R{i}", "severity": "low"} for i in range(30)]
        skill = build(findings=findings)
        assert sum(bool(re.match(r"- R\d+:", line)) for line in skill.body) == 5
        assert len(skill.body) <= MAX_BODY_LINES

    def test_no_findings_means_no_project_section(self) -> None:
        assert not any("Costing the most" in line for line in build().body)

    def test_every_language_has_a_section(self) -> None:
        text = "\n".join(build().body)
        for name in ("Python", "JavaScript", "TypeScript", "Java", "Go"):
            assert f"## {name}: what costs the most" in text
        assert set(AnalysisLanguages.names()) == {
            "python",
            "javascript",
            "typescript",
            "java",
            "go",
        }


@pytest.mark.parametrize("writer", sorted(WRITERS))
class TestWritersAgainstGoldenFiles:
    def test_files_match_the_snapshot(self, writer: str, tmp_path: Path) -> None:
        publish([SAMPLE, ALWAYS], [writer], tmp_path)
        written = sorted(p for p in tmp_path.rglob("*") if p.is_file())
        assert written
        for path in written:
            golden = GOLDEN / writer / path.relative_to(tmp_path)
            actual = path.read_text(encoding="utf-8")
            if os.environ.get("UPDATE_SNAPSHOTS"):
                golden.parent.mkdir(parents=True, exist_ok=True)
                golden.write_text(actual, encoding="utf-8")
            assert actual == golden.read_text(encoding="utf-8"), golden
        names = {p.relative_to(tmp_path) for p in written}
        expected = {
            p.relative_to(GOLDEN / writer)
            for p in (GOLDEN / writer).rglob("*")
            if p.is_file()
        }
        assert names == expected  # no file missing, none unexpected

    def test_a_second_run_changes_nothing(self, writer: str, tmp_path: Path) -> None:
        publish([SAMPLE], [writer], tmp_path)
        again = publish([SAMPLE], [writer], tmp_path)
        assert {r.status for r in again} == {"unchanged"}

    def test_a_dry_run_writes_nothing(self, writer: str, tmp_path: Path) -> None:
        results = publish([SAMPLE], [writer], tmp_path, dry_run=True)
        assert list(tmp_path.iterdir()) == []
        assert {r.status for r in results} == {"would create"}

    def test_a_changed_skill_is_updated(self, writer: str, tmp_path: Path) -> None:
        publish([SAMPLE], [writer], tmp_path)
        changed = SkillDocument(**{**SAMPLE.__dict__, "body": ("New text.",)})
        statuses = {r.status for r in publish([changed], [writer], tmp_path)}
        assert "updated" in statuses


class TestProjectSkill:
    def test_describes_the_project_from_its_facts(self) -> None:
        skill = ProjectSkill(INSIGHTS, ARCHITECTURE).build()
        text = "\n".join(skill.body)
        assert "Languages: python (12 files). Framework: FastAPI." in text
        assert "- install: `pip install -e .` (pyproject.toml)" in text
        assert "Python >=3.9" not in text  # a prerequisite is not a command
        assert "- shop/main.py: FastAPI app" in text and "1 HTTP routes" in text
        assert "- shop/db.py: imported by 9 files, imports 1" in text
        assert "- shop/pay.py: complexity 40" in text
        assert skill.title == "shop: project map"

    def test_lists_the_architecture_rules(self) -> None:
        text = "\n".join(ProjectSkill(INSIGHTS, ARCHITECTURE).build().body)
        assert "Code under api must not import db (rule: no-db-in-api)." in text
        assert "Layers, top to bottom: api, core, db." in text

    def test_leaves_out_sections_without_facts(self) -> None:
        text = "\n".join(ProjectSkill({"project": {"name": "x"}}).build().body)
        assert "## Architecture rules" not in text and "## Run and test" not in text
        assert "## Ask GNOST" in text

    def test_long_lists_are_cut_and_the_reference_has_more(self) -> None:
        many = {
            **INSIGHTS,
            "hotspots": [
                {"file": f"f{i}.py", "fan_in": i, "fan_out": 0} for i in range(40)
            ],
        }
        skill = ProjectSkill(many).build()
        assert len(skill.body) <= MAX_BODY_LINES
        assert sum(line.startswith("- f") for line in skill.body) == 5
        assert sum(line.startswith("- f") for line in skill.reference) == 25

    def test_the_same_facts_give_the_same_skill(self) -> None:
        assert ProjectSkill(INSIGHTS).build() == ProjectSkill(INSIGHTS).build()

    def test_points_at_the_projects_own_rules_before_anything_else(self) -> None:
        rules = (
            OwnRule("CLAUDE.md", "instructions"),
            OwnRule(".claude/rules/a.md", "rule"),
        )
        body = ProjectSkill(INSIGHTS, own_rules=rules).build().body
        start = body.index("## This project's own rules: read these first")
        assert body[start + 1 : start + 3] == (
            "- CLAUDE.md",
            "- .claude/rules/a.md (rule)",
        )
        assert start < body.index("## Run and test")

    def test_many_own_rules_are_cut_with_a_count(self) -> None:
        rules = tuple(OwnRule(f".claude/skills/s{i}", "skill") for i in range(11))
        text = "\n".join(ProjectSkill(INSIGHTS, own_rules=rules).build().body)
        assert text.count("(skill)") == 8 and "- and 3 more" in text

    def test_shows_two_commands_per_group_and_the_check_commands(self) -> None:
        step = lambda text: {"text": text, "source": "Makefile", "command": True}  # noqa: E731
        facts = {
            **INSIGHTS,
            "quickstart": {
                "test": [step("make test"), step("pytest"), step("make check")],
                "check": [step("make lint"), step("make typecheck")],
            },
        }
        skill = ProjectSkill(facts).build()
        assert sum(line.startswith("- test:") for line in skill.body) == 2
        assert "- check: `make lint` (Makefile)" in skill.body
        assert sum(line.startswith("- test:") for line in skill.reference) == 3

    def test_scripts_run_directly_are_one_line_after_the_app_entry(self) -> None:
        entry = lambda f, r, p: {"file": f, "reason": r, "priority": p}  # noqa: E731
        facts = {
            **INSIGHTS,
            "entry_points": [
                entry("scripts/a.py", "__main__ guard", "secondary"),
                entry("scripts/b.py", "__main__ guard", "secondary"),
                entry("app/main.py", "FastAPI app initialization", "primary"),
            ],
        }
        lines = ProjectSkill(facts).build().body
        start = lines.index("## Where it starts")
        assert lines[start + 1 : start + 3] == (
            "- app/main.py: FastAPI app initialization",
            "- 2 scripts run directly (`__main__` guard): scripts/a.py, scripts/b.py",
        )
        assert sum("__main__" in line for line in lines) == 1

    def test_many_scripts_are_cut_with_a_count(self) -> None:
        scripts = [
            {"file": f"s{i}.py", "reason": "__main__ guard", "priority": "secondary"}
            for i in range(8)
        ]
        text = "\n".join(
            ProjectSkill({**INSIGHTS, "entry_points": scripts}).build().body
        )
        assert "- 8 scripts run directly (`__main__` guard): s0.py" in text
        assert "s4.py, and 3 more" in text

    def test_says_one_file_not_1_files(self) -> None:
        facts = {**INSIGHTS, "hotspots": [{"file": "a.py", "fan_in": 1, "fan_out": 0}]}
        assert (
            "- a.py: imported by 1 file, imports 0" in ProjectSkill(facts).build().body
        )


class TestBuildSkills:
    def test_the_quality_skill_knows_about_the_projects_own_rules(self) -> None:
        context = SkillContext(
            ("python",), own_rules=(OwnRule("CLAUDE.md", "instructions"),)
        )
        (quality,), _ = build_skills("quality", context)
        assert not any("Docstrings and style (ruff)" in x for x in quality.body)

    def test_all_skips_the_project_skill_when_onboard_has_not_run(self) -> None:
        skills, skipped = build_skills("all", SkillContext(("python",)))
        assert [s.name for s in skills] == ["gnost-quality"]
        assert "run `gnost onboard .` first" in skipped[0]

    def test_a_named_skill_that_cannot_be_built_is_an_error(self) -> None:
        with pytest.raises(SkillError, match="gnost onboard"):
            build_skills("project", SkillContext(("python",)))

    def test_all_builds_both_when_the_facts_exist(self) -> None:
        skills, skipped = build_skills("all", SkillContext(("python",), INSIGHTS))
        assert [s.name for s in skills] == [
            "gnost-quality",
            "gnost-project",
        ] and not skipped

    def test_findings_come_from_the_last_analyze_report(self, tmp_path: Path) -> None:
        assert read_findings(tmp_path) is None
        report = tmp_path / ".gnost" / "analysis"
        report.mkdir(parents=True)
        (report / "analysis.json").write_text(
            json.dumps({"findings": [{"rule_id": "X"}]})
        )
        assert read_findings(tmp_path) == [{"rule_id": "X"}]
        (report / "analysis.json").write_text("[1]")
        assert read_findings(tmp_path) is None

    def test_missing_or_broken_insights_read_as_none(self, tmp_path: Path) -> None:
        assert read_insights(tmp_path) is None
        (tmp_path / ".gnost").mkdir()
        (tmp_path / ".gnost" / "insights.json").write_text("{broken", encoding="utf-8")
        assert read_insights(tmp_path) is None


class TestFrontmatter:
    TRICKY = SkillDocument(
        name="gnost-tricky",
        title="Tricky",
        description='How p2 is laid out: run # and "quote" it, - start',
        refresh="gnost skill",
        body=("x",),
        paths=("**/*.py",),
    )

    @pytest.mark.parametrize("writer", ["claude-skills", "claude-rules", "cursor"])
    def test_it_reads_back_as_yaml_with_the_same_description(
        self, writer: str, tmp_path: Path
    ) -> None:
        publish([self.TRICKY], [writer], tmp_path)
        (path,) = (
            p
            for p in tmp_path.rglob("*")
            if p.is_file() and p.suffix != "" and p.name != "reference.md"
        )
        head = path.read_text(encoding="utf-8").split("---\n")[1]
        fields = yaml.safe_load(
            head.replace("globs: **/*.py", "globs: x")
        )  # Cursor's own globs
        if writer != "claude-rules":  # that file has paths only
            assert fields["description"] == self.TRICKY.description

    def test_a_plain_description_stays_plain(self, tmp_path: Path) -> None:
        publish([SAMPLE], ["claude-skills"], tmp_path)
        text = (tmp_path / ".claude/skills/gnost-sample/SKILL.md").read_text(
            encoding="utf-8"
        )
        assert "description: A fixed skill for the writer snapshots.\n" in text


class TestAgentsMdWriter:
    def test_keeps_the_users_text_around_the_block(self, tmp_path: Path) -> None:
        agents = tmp_path / "AGENTS.md"
        agents.write_text("# Mine\n\nRun the tests first.\n", encoding="utf-8")
        publish([SAMPLE], ["agents-md"], tmp_path)
        text = agents.read_text(encoding="utf-8")
        assert (
            text.startswith("# Mine\n\nRun the tests first.\n") and "- a rule" in text
        )
        agents.write_text(text + "\n## After\n\nMy notes.\n", encoding="utf-8")
        changed = SkillDocument(**{**SAMPLE.__dict__, "body": ("New text.",)})
        publish([changed], ["agents-md"], tmp_path)
        text = agents.read_text(encoding="utf-8")
        assert text.count(section_markers(SAMPLE)[0]) == 1
        assert "- a rule" not in text and "New text." in text
        assert text.endswith("My notes.\n")

    def test_each_skill_has_its_own_section(self, tmp_path: Path) -> None:
        publish([SAMPLE, ALWAYS], ["agents-md"], tmp_path)
        changed = SkillDocument(**{**SAMPLE.__dict__, "body": ("New text.",)})
        publish([changed], ["agents-md"], tmp_path)  # only one skill given
        text = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
        assert "New text." in text and "Short." in text  # the other section stays

    def test_knows_which_skills_it_has_written(self, tmp_path: Path) -> None:
        writer = AgentsMdWriter()
        assert not writer.installed(SAMPLE, tmp_path)
        (tmp_path / "AGENTS.md").write_text("# Mine\n", encoding="utf-8")
        assert not writer.installed(SAMPLE, tmp_path)
        publish([SAMPLE], ["agents-md"], tmp_path)
        assert writer.installed(SAMPLE, tmp_path) and not writer.installed(
            ALWAYS, tmp_path
        )


class TestCopilotWriter:
    def test_keeps_the_users_text_around_the_block(self, tmp_path: Path) -> None:
        target = tmp_path / ".github" / "copilot-instructions.md"
        target.parent.mkdir(parents=True)
        target.write_text("# Mine\n\nRun the tests first.\n", encoding="utf-8")
        publish([SAMPLE], ["copilot"], tmp_path)
        text = target.read_text(encoding="utf-8")
        assert (
            text.startswith("# Mine\n\nRun the tests first.\n") and "- a rule" in text
        )
        target.write_text(text + "\n## After\n\nMy notes.\n", encoding="utf-8")
        changed = SkillDocument(**{**SAMPLE.__dict__, "body": ("New text.",)})
        publish([changed], ["copilot"], tmp_path)
        text = target.read_text(encoding="utf-8")
        assert text.count(section_markers(SAMPLE)[0]) == 1
        assert "- a rule" not in text and "New text." in text
        assert text.endswith("My notes.\n")


class TestRefreshInstalled:
    def test_rewrites_only_where_the_skill_already_is(self, tmp_path: Path) -> None:
        publish([SAMPLE], ["cursor", "agents-md"], tmp_path)
        changed = SkillDocument(**{**SAMPLE.__dict__, "body": ("New text.",)})
        results = refresh_installed(changed, tmp_path)
        assert {r.status for r in results} == {"updated"} and len(results) == 2
        assert not (tmp_path / ".claude").exists()  # not installed there: not created
        assert "New text." in (tmp_path / ".cursor/rules/gnost-sample.mdc").read_text(
            encoding="utf-8"
        )

    def test_does_nothing_when_the_skill_is_nowhere(self, tmp_path: Path) -> None:
        assert refresh_installed(SAMPLE, tmp_path) == []
        assert list(tmp_path.iterdir()) == []


def test_replacing_a_block_that_is_missing_returns_none() -> None:
    assert replace_block("no markers", "<!-- a -->", "<!-- b -->", "x") is None


class TestAgentsSkillsWriter:
    def test_it_writes_the_same_skill_into_the_agents_folder(
        self, tmp_path: Path
    ) -> None:
        publish([SAMPLE], ["claude-skills", "agents-skills"], tmp_path)
        claude = tmp_path / ".claude/skills/gnost-sample"
        agents = tmp_path / ".agents/skills/gnost-sample"
        for name in ("SKILL.md", "reference.md"):
            assert (agents / name).read_text() == (claude / name).read_text()

    def test_it_reads_back_as_yaml(self, tmp_path: Path) -> None:
        publish([TestFrontmatter.TRICKY], ["agents-skills"], tmp_path)
        text = (tmp_path / ".agents/skills/gnost-tricky/SKILL.md").read_text()
        fields = yaml.safe_load(text.split("---\n")[1])
        assert fields["description"] == TestFrontmatter.TRICKY.description

    def test_a_refresh_follows_the_skill_into_the_agents_folder(
        self, tmp_path: Path
    ) -> None:
        publish([SAMPLE], ["agents-skills"], tmp_path)
        changed = SkillDocument(**{**SAMPLE.__dict__, "body": ("new text",)})
        refresh_installed(changed, tmp_path)
        text = (tmp_path / ".agents/skills/gnost-sample/SKILL.md").read_text()
        assert "new text" in text
        assert not (tmp_path / ".claude").exists()

    def test_the_trust_and_name_hint_is_given_once(self) -> None:
        found = hints(["claude-skills", "agents-skills", "agents-skills"])
        assert len(found) == 1 and "/trust" in found[0]
        assert hints(["claude-skills", "cursor"]) == []


class TestSkillCommand:
    def project(self, root: Path) -> Path:
        (root / "app.py").write_text("def f():\n    return 1\n", encoding="utf-8")
        (root / "ui.js").write_text("function a() {}\n", encoding="utf-8")
        return root

    def test_writes_the_default_skill_for_the_languages_found(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert skill_command.run(str(self.project(tmp_path))) == 0
        skill = tmp_path / ".claude" / "skills" / "gnost-quality" / "SKILL.md"
        text = skill.read_text(encoding="utf-8")
        assert "Python and JavaScript code" in text and "## Java:" not in text
        assert "created" in capsys.readouterr().out

    def test_the_default_writes_both_agent_folders_and_prints_the_hint(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        skill_command.run(str(self.project(tmp_path)))
        assert (tmp_path / ".claude/skills/gnost-quality/SKILL.md").is_file()
        assert (tmp_path / ".agents/skills/gnost-quality/SKILL.md").is_file()
        assert "/trust" in capsys.readouterr().out

    def test_all_writers_and_a_chosen_language(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        skill_command.run(str(tmp_path), writers=["all"], languages=["java"])
        assert (tmp_path / "AGENTS.md").exists() and (
            tmp_path / ".cursor" / "rules"
        ).is_dir()
        assert "## Java:" in (tmp_path / "AGENTS.md").read_text(encoding="utf-8")

    def test_after_onboard_the_project_skill_is_written_too(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        (tmp_path / ".git").mkdir()
        self.project(tmp_path)
        onboard(path=str(tmp_path), progress=False)
        capsys.readouterr()
        assert skill_command.run(str(tmp_path)) == 0
        skill = tmp_path / ".claude" / "skills" / "gnost-project" / "SKILL.md"
        assert "Languages: javascript (1 file), python (1 file)" in skill.read_text(
            encoding="utf-8"
        )
        assert "skipped" not in capsys.readouterr().out
        assert skill_command.run(str(tmp_path), kind="project") == 0

    def test_onboard_refreshes_the_project_skill_where_it_was_written(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        (tmp_path / ".git").mkdir()
        self.project(tmp_path)
        onboard(path=str(tmp_path), progress=False)
        skill_command.run(str(tmp_path), kind="project", writers=["cursor"])
        (tmp_path / "more.py").write_text("def g():\n    return 2\n", encoding="utf-8")
        capsys.readouterr()
        onboard(path=str(tmp_path), progress=False)
        assert "Refreshed the project skill" in capsys.readouterr().out
        text = (tmp_path / ".cursor/rules/gnost-project.mdc").read_text(
            encoding="utf-8"
        )
        assert "python (2 files)" in text
        assert not (
            tmp_path / ".claude"
        ).exists()  # never written where it was not asked for

    def test_onboard_writes_no_skill_when_none_exists(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        self.project(tmp_path)
        onboard(path=str(tmp_path), progress=False)
        assert sorted(p.name for p in tmp_path.iterdir()) == [
            ".git",
            ".gnost",
            "app.py",
            "ui.js",
        ]

    def test_a_named_project_skill_without_onboard_is_a_usage_error(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self.project(tmp_path)
        assert skill_command.run(str(tmp_path), kind="project") == 2
        assert "gnost onboard" in capsys.readouterr().err
        assert not (tmp_path / ".claude").exists()

    def test_a_dry_run_writes_nothing(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        skill_command.run(str(tmp_path), dry_run=True)
        assert sorted(p.name for p in tmp_path.iterdir()) == ["app.py", "ui.js"]

    def test_a_missing_folder_or_an_empty_project_is_a_usage_error(
        self, tmp_path: Path
    ) -> None:
        assert skill_command.run(str(tmp_path / "nope")) == 2
        assert skill_command.run(str(tmp_path)) == 2

    def test_the_real_cli_accepts_the_options(self, tmp_path: Path) -> None:
        self.project(tmp_path)
        proc = subprocess.run(
            [
                sys.executable,
                "-m",
                "gnost.cli.app",
                "skill",
                str(tmp_path),
                "--writer",
                "cursor",
                "--dry-run",
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 0, proc.stderr
        assert "would create" in proc.stdout and "gnost-quality.mdc" in proc.stdout


class TestWriterRename:
    def test_the_old_name_is_an_alias_of_the_new_one(self) -> None:
        assert canonical_writer("agent-skills") == "claude-skills"
        assert canonical_writer("cursor") == "cursor"

    def test_the_old_name_still_writes_where_the_new_one_does(
        self, tmp_path: Path
    ) -> None:
        old = publish([SAMPLE], ["agent-skills"], tmp_path / "old")
        new = publish([SAMPLE], ["claude-skills"], tmp_path / "new")
        assert [r.path.relative_to(tmp_path / "old") for r in old] == [
            r.path.relative_to(tmp_path / "new") for r in new
        ]

    def test_the_command_accepts_the_old_name(self, tmp_path: Path) -> None:
        (tmp_path / "app.py").write_text("x = 1\n", encoding="utf-8")
        assert skill_command.run(str(tmp_path), "quality", ["agent-skills"]) == 0
        assert (tmp_path / ".claude/skills/gnost-quality/SKILL.md").is_file()
        assert not (tmp_path / ".agents").exists()

    def test_the_help_lists_the_new_name_not_the_old_one(self) -> None:
        assert "claude-skills" in skill_command.WRITERS
        assert "agent-skills" not in skill_command.WRITERS


class TestSkillWritersFromConfig:
    def project(self, root: Path, toml: str = "") -> Path:
        (root / "app.py").write_text("def f():\n    return 1\n", encoding="utf-8")
        if toml:
            (root / ".gnost.toml").write_text(toml, encoding="utf-8")
        return root

    def test_the_file_picks_the_writers(self, tmp_path: Path) -> None:
        self.project(tmp_path, '[skill]\nwriters = ["claude"]\n')
        assert skill_command.run(str(tmp_path)) == 0
        assert (tmp_path / ".claude/skills/gnost-quality/SKILL.md").is_file()
        assert not (tmp_path / ".agents").exists()

    def test_the_flag_wins_over_the_file(self, tmp_path: Path) -> None:
        self.project(tmp_path, '[skill]\nwriters = ["claude"]\n')
        skill_command.run(str(tmp_path), writers=["agents-skills"])
        assert (tmp_path / ".agents/skills/gnost-quality/SKILL.md").is_file()
        assert not (tmp_path / ".claude").exists()

    def test_a_bad_name_in_the_file_stops_the_run(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self.project(tmp_path, '[skill]\nwriters = ["vim"]\n')
        assert skill_command.run(str(tmp_path)) == 2
        assert "unknown vim" in capsys.readouterr().err
