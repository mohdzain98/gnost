"""The UI reader: the core's counts summed over a project's files, and the stack its config declares."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from gnost.ui import UiFacts, UiReader, UiStack, read_stack

pytest.importorskip("gnost._core")

APP = Path(__file__).resolve().parents[1] / "fixtures" / "ui_app"


def files_of(root: Path) -> list[str]:
    return sorted(str(p) for p in root.rglob("*") if p.is_file())


def write(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class TestUiReader:
    def test_it_sums_the_counts_of_every_ui_file(self) -> None:
        facts = UiReader().read(APP, files_of(APP))
        groups = facts.counts.groups
        assert (
            facts.files == 4
        )  # Button.tsx, styles.css, index.html, tailwind.config.ts
        assert groups["ui.layout"] == {"flex": 2}
        assert groups["ui.helper"] == {"cn": 1, "cva": 1}
        assert groups["ui.css.flavor"] == {"tailwind_v3": 1}
        assert groups["ui.library"] == {"radix": 1}

    def test_files_that_are_not_ui_files_are_left_out(self, tmp_path: Path) -> None:
        write(tmp_path, "a.py", "x = 1\n")
        write(tmp_path, "notes.md", "# flex p-4\n")
        facts = UiReader().read(tmp_path, files_of(tmp_path))
        assert facts.files == 0 and facts.empty

    def test_gitignored_files_are_left_out(self, tmp_path: Path) -> None:
        write(tmp_path, ".gitignore", "copy/\n")
        write(tmp_path, "copy/a.html", '<div class="flex p-4"></div>')
        write(tmp_path, "a.html", '<div class="grid"></div>')
        facts = UiReader().read(tmp_path, files_of(tmp_path))
        assert facts.counts.groups["ui.layout"] == {"grid": 1}

    def test_generated_and_minified_files_are_left_out(self, tmp_path: Path) -> None:
        write(tmp_path, "gen.html", '<!-- @generated -->\n<div class="flex"></div>')
        write(tmp_path, "app.min.css", ".a{color:#fff}")
        write(tmp_path, "real.html", '<div class="grid"></div>')
        facts = UiReader().read(tmp_path, files_of(tmp_path))
        assert facts.files == 1

    def test_a_file_over_the_size_limit_is_left_out(self, tmp_path: Path) -> None:
        write(tmp_path, "huge.css", "a{color:red}" * 100_000)
        write(tmp_path, "real.html", '<div class="grid"></div>')
        facts = UiReader().read(tmp_path, files_of(tmp_path))
        assert facts.files == 1

    def test_deeply_nested_markup_does_not_crash_the_reader(
        self, tmp_path: Path
    ) -> None:
        write(tmp_path, "deep.html", "<div>" * 20_000 + "x" + "</div>" * 20_000)
        UiReader().read(tmp_path, files_of(tmp_path))

    def test_a_project_without_ui_code_is_empty(self, tmp_path: Path) -> None:
        facts = UiReader().read(tmp_path, [])
        assert facts == UiFacts(facts.counts, 0, UiStack())
        assert facts.empty


class TestReadStack:
    def test_it_reads_the_config_of_the_fixture(self) -> None:
        stack = read_stack(APP)
        assert stack.tailwind == "3" and stack.config == "tailwind.config.ts"
        assert stack.dark_mode == "class" and stack.sorted_classes
        assert stack.plugins == ("tailwindcss-animate",)
        assert stack.helpers == ("class-variance-authority", "clsx", "tailwind-merge")
        assert stack.shadcn == "new-york"

    def test_the_v4_packages_name_version_four(self, tmp_path: Path) -> None:
        write(
            tmp_path,
            "package.json",
            json.dumps({"devDependencies": {"@tailwindcss/vite": "^4.0.0"}}),
        )
        assert read_stack(tmp_path).tailwind == "4"

    def test_a_dependency_range_gives_its_major_version(self, tmp_path: Path) -> None:
        write(
            tmp_path,
            "package.json",
            json.dumps({"dependencies": {"tailwindcss": "~3.4.1"}}),
        )
        assert read_stack(tmp_path).tailwind == "3"

    def test_no_files_mean_no_tailwind(self, tmp_path: Path) -> None:
        assert read_stack(tmp_path) == UiStack()
        assert not read_stack(tmp_path).uses_tailwind

    def test_broken_json_is_ignored(self, tmp_path: Path) -> None:
        write(tmp_path, "package.json", "{not json")
        write(tmp_path, "components.json", "[1, 2]")
        assert read_stack(tmp_path) == UiStack()

    def test_a_shadcn_config_without_a_style_says_default(self, tmp_path: Path) -> None:
        write(tmp_path, "components.json", "{}")
        assert (
            read_stack(tmp_path).shadcn == ""
        )  # an empty file is not a shadcn project
        write(tmp_path, "components.json", '{"tailwind": {}}')
        assert read_stack(tmp_path).shadcn == "default"

    def test_the_dark_mode_is_read_from_a_selector_config(self, tmp_path: Path) -> None:
        write(tmp_path, "tailwind.config.js", "module.exports = { darkMode: 'media' }")
        assert read_stack(tmp_path).dark_mode == "media"
