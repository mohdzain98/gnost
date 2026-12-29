"""The ui skill: conventions only where a choice clearly dominates, descriptions for the rest."""

from __future__ import annotations

import io
from contextlib import redirect_stdout
from pathlib import Path

import pytest

from gnost.cli.commands import skill as skill_command
from gnost.facts import StyleCounts
from gnost.skills import MAX_BODY_LINES, SkillContext, SkillError, UiSkill, build_skills
from gnost.skills.ui import Counts
from gnost.ui import UiFacts, UiStack

APP = Path(__file__).resolve().parents[1] / "fixtures" / "ui_app"


def facts(groups: dict[str, dict[str, int]], stack: UiStack | None = None) -> UiFacts:
    return UiFacts(StyleCounts(groups), 10, stack or UiStack(tailwind="3"))


def body(groups: dict[str, dict[str, int]], stack: UiStack | None = None) -> str:
    return "\n".join(UiSkill(facts(groups, stack)).build().body)


class TestCounts:
    GROUPS = {"ui.length": {"2": 10, "4": 80, "10": 10}, "ui.x": {"a": 3, "b": 1}}

    def test_the_leading_option_has_its_share_of_all_cases(self) -> None:
        choice = Counts(self.GROUPS).choice("ui.x")
        assert (choice.option, choice.share, choice.cases) == ("a", 0.75, 4)

    def test_a_choice_can_be_limited_to_some_options(self) -> None:
        assert Counts(self.GROUPS).choice("ui.x", ("b",)).share == 1.0

    def test_a_missing_group_has_no_choice(self) -> None:
        assert Counts({}).choice("ui.x") is None

    def test_percentiles_read_a_numeric_group(self) -> None:
        counts = Counts(self.GROUPS)
        assert (
            counts.percentile("ui.length", 50),
            counts.percentile("ui.length", 90),
        ) == (4, 4)
        assert counts.percentile("ui.length", 99) == 10

    def test_the_top_options_break_ties_by_name(self) -> None:
        assert Counts({"g": {"b": 2, "a": 2, "c": 1}}).top("g", 2) == [
            ("a", 2),
            ("b", 2),
        ]


class TestUiSkill:
    def test_a_clear_choice_becomes_a_convention_with_its_evidence(self) -> None:
        text = body({"ui.spacing.kind": {"scale": 95, "arbitrary": 5}})
        assert (
            "- Space with the Tailwind scale (`p-4`, `gap-2`), not arbitrary values (`p-[13px]`). (95% of 100)"
            in text
        )

    def test_a_choice_under_eighty_percent_is_not_a_rule(self) -> None:
        assert "Space with" not in body(
            {"ui.spacing.kind": {"scale": 70, "arbitrary": 30}}
        )

    def test_a_choice_with_fewer_than_twenty_cases_is_not_a_rule(self) -> None:
        assert "Space with" not in body({"ui.spacing.kind": {"scale": 19}})

    def test_semantic_colours_are_a_rule_and_keywords_do_not_count(self) -> None:
        text = body({"ui.color.source": {"semantic": 40, "palette": 2, "keyword": 500}})
        assert "Colour with semantic tokens (`bg-primary`" in text

    def test_palette_colours_are_a_rule_too(self) -> None:
        assert "Colour with the palette" in body({"ui.color.source": {"palette": 30}})

    def test_the_class_helper_needs_only_five_cases(self) -> None:
        text = body({"ui.helper": {"cn": 5, "cva": 40}})
        assert "Combine class names with `cn()`." in text

    def test_variants_after_the_base_classes_are_a_rule(self) -> None:
        text = body({"ui.order": {"variants_last": 45, "variants_mixed": 5}})
        assert "Write variant classes (`md:`, `hover:`) after the base classes" in text

    def test_css_tokens_and_units_are_rules(self) -> None:
        text = body(
            {
                "ui.css.color": {"token": 30},
                "ui.css.unit": {"rem": 25, "px": 2, "percent": 99},
            }
        )
        assert "take colours from custom properties" in text
        assert "In CSS, size with `rem`, not `px`." in text

    def test_no_apply_is_a_rule_only_with_enough_class_lists(self) -> None:
        assert "does not use `@apply`" in body({"ui.length": {"3": 25}})
        assert "does not use `@apply`" not in body(
            {"ui.length": {"3": 25}, "ui.css.apply": {"apply": 2}}
        )
        assert "does not use `@apply`" not in body(
            {"ui.length": {"3": 5}, "ui.family": {"flex": 1}}
        )

    def test_the_most_certain_conventions_come_first(self) -> None:
        text = body(
            {
                "ui.spacing.kind": {"scale": 85, "arbitrary": 15},
                "ui.order": {"variants_last": 100},
            }
        )
        assert text.index("Write variant classes") < text.index("Space with")

    def test_what_is_common_is_described_not_required(self) -> None:
        groups = {
            "ui.family": {"padding": 60, "flex": 30, "other": 10},
            "ui.layout": {"flex": 80, "grid": 20},
            "ui.variant": {"md": 7, "lg": 3, "dark": 2, "hover": 9},
            "ui.spacing.step": {"4": 5, "2": 3},
            "ui.color.palette": {"slate": 4},
            "ui.length": {"4": 30, "8": 10},
            "ui.css.var": {"color": 6},
        }
        text = body(groups)
        assert "- Most used utilities: padding 60%, flex 30%." in text
        assert "- Layout: flex 80%, grid 20%." in text
        assert "- Breakpoints: md (7), lg (3)." in text
        assert "- Dark mode: `dark:` variants (2)." in text
        assert "- Spacing steps in use: 4, 2." in text
        assert "- Elements usually have about 4 classes; 90% have 8 or fewer." in text
        assert "- CSS custom properties: `--color-*` (6)." in text

    def test_the_stack_comes_from_the_config(self) -> None:
        stack = UiStack(
            tailwind="4",
            sorted_classes=True,
            plugins=("daisyui",),
            helpers=("clsx",),
            shadcn="new-york",
        )
        text = body({"ui.library": {"radix": 3}}, stack)
        assert "- Tailwind CSS v4." in text
        assert "Component libraries: shadcn/ui (new-york style), Radix UI." in text
        assert "Prettier sorts the classes" in text
        assert (
            "Tailwind plugins: daisyui." in text
            and "Class helpers installed: clsx." in text
        )

    def test_the_version_falls_back_to_the_stylesheets(self) -> None:
        text = body(
            {"ui.css.flavor": {"tailwind_v4": 1}}, UiStack(config="tailwind.config.ts")
        )
        assert "Tailwind CSS v4 (tailwind.config.ts)." in text

    def test_a_project_without_tailwind_says_plain_css(self) -> None:
        assert "No Tailwind: the styles are plain CSS." in body(
            {"ui.css.unit": {"px": 3}}, UiStack()
        )

    def test_the_body_stays_under_the_cap_and_the_reference_has_the_rest(self) -> None:
        families = {f"family{i}": 100 - i for i in range(30)}
        skill = UiSkill(facts({"ui.family": families, "ui.css.var": {"a": 1}})).build()
        assert len(skill.body) <= MAX_BODY_LINES
        assert skill.reference[0] == "# More about this project's UI"
        assert len(skill.reference) > len(skill.body) // 3

    def test_it_applies_to_markup_and_stylesheets(self) -> None:
        skill = UiSkill(facts({"ui.family": {"flex": 30}})).build()
        assert skill.name == "gnost-ui" and skill.refresh == "gnost skill --kind ui"
        assert "**/*.tsx" in skill.paths and "**/*.css" in skill.paths

    def test_a_project_without_ui_code_is_refused(self) -> None:
        with pytest.raises(SkillError, match="no Tailwind classes or CSS"):
            UiSkill(UiFacts(StyleCounts({}), 0, UiStack())).build()

    def test_the_same_facts_give_the_same_skill(self) -> None:
        groups = {
            "ui.family": {"padding": 5, "flex": 5},
            "ui.spacing.step": {"4": 2, "2": 2},
        }
        assert UiSkill(facts(groups)).build() == UiSkill(facts(groups)).build()


class TestBuildSkillsWithUi:
    def test_all_includes_it_when_the_project_has_ui_code(self) -> None:
        context = SkillContext(("python",), ui=facts({"ui.family": {"flex": 30}}))
        skills, skipped = build_skills("all", context)
        assert [s.name for s in skills] == ["gnost-quality", "gnost-ui"]
        assert not [n for n in skipped if n.startswith("ui")]

    def test_all_leaves_it_out_without_a_note_when_there_is_none(self) -> None:
        skills, skipped = build_skills("all", SkillContext(("python",)))
        assert [s.name for s in skills] == ["gnost-quality"]
        assert not [n for n in skipped if n.startswith("ui")]

    def test_naming_it_without_ui_code_is_an_error(self) -> None:
        with pytest.raises(SkillError, match="no UI code found"):
            build_skills("ui", SkillContext(("python",)))


class TestSkillCommandForUi:
    def test_it_writes_the_skill_for_the_fixture_project(self, tmp_path: Path) -> None:
        import shutil

        root = tmp_path / "app"
        shutil.copytree(APP, root)
        with redirect_stdout(io.StringIO()):
            code = skill_command.run(str(root), kind="ui", languages=("javascript",))
        written = root / ".claude" / "skills" / "gnost-ui" / "SKILL.md"
        assert code == 0 and written.is_file()
        text = written.read_text(encoding="utf-8")
        assert "Tailwind CSS v3 (tailwind.config.ts, dark mode: class)." in text
        assert "Component libraries: shadcn/ui (new-york style), Radix UI." in text

    def test_a_python_project_gets_no_ui_skill_from_all(self, tmp_path: Path) -> None:
        (tmp_path / "a.py").write_text("x = 1\n", encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            skill_command.run(str(tmp_path))
        assert not (tmp_path / ".claude" / "skills" / "gnost-ui").exists()

    def test_naming_the_ui_skill_in_a_python_project_is_a_usage_error(
        self, tmp_path: Path
    ) -> None:
        (tmp_path / "a.py").write_text("x = 1\n", encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            assert skill_command.run(str(tmp_path), kind="ui") == 2
