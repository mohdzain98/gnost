"""`gnost learn` on JavaScript and TypeScript: counts from the Rust core, rules, tooling and the skill."""

from __future__ import annotations

from pathlib import Path

import pytest

from gnost.cli.commands import learn as learn_command
from gnost.facts import StyleCounts
from gnost.learn import (
    ProfileStore,
    StyleProfile,
    derive_rules,
    merge_profiles,
    read_counts,
    read_tooling,
)
from gnost.skills import StyleSkill

TS_FILE = """import axios from 'axios';
import type { Item } from './item';

export interface Cart { items: Item[] }

export function totalPrice(items: Item[], rate: number): number {
  try {
    return items.length * rate;
  } catch (e: unknown) {
    throw new Error(`bad ${rate}`);
  }
}

export const MAX_ITEMS = 10;
"""


@pytest.fixture(autouse=True)
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A learn home and a user home inside tmp_path, so tests never touch the real ones."""
    (tmp_path / "userhome").mkdir()
    monkeypatch.setenv("GNOST_LEARN_DIR", str(tmp_path / "learnhome"))
    monkeypatch.setenv("HOME", str(tmp_path / "userhome"))
    monkeypatch.setenv("USERPROFILE", str(tmp_path / "userhome"))
    monkeypatch.setenv("GNOST_NO_UPDATE_CHECK", "1")
    return tmp_path / "learnhome"


def repo(root: Path, files: int = 25) -> Path:
    root.mkdir()
    for n in range(files):
        (root / f"cart-{n}.ts").write_text(TS_FILE, encoding="utf-8")
    return root


def profile(groups: dict[str, dict[str, int]]) -> StyleProfile:
    return StyleProfile(
        name="me",
        role="me",
        repo_id="r",
        files=1,
        score=None,
        counts=StyleCounts(groups),
        tooling={},
        learned="2026-12-28",
    )


class TestEsCounts:
    def test_the_core_counts_typescript_choices(self, tmp_path: Path) -> None:
        pytest.importorskip("gnost._core")
        root = repo(tmp_path / "repo", files=3)
        counts, files = read_counts([str(p) for p in sorted(root.glob("*.ts"))], root)
        groups = counts.groups
        assert files == 3
        assert groups["es.naming.function"] == {"camel": 3}
        assert groups["es.naming.file"] == {"kebab": 3}
        assert groups["es.types.declaration"] == {"interface": 3}
        assert groups["es.imports.type_only"] == {"statement": 3}
        assert groups["es.libs.http"] == {"axios": 3}
        assert groups["es.errors.throw"] == {"error_class": 3}
        assert groups["es.errors.catch"] == {"typed": 3}
        assert groups["es.exports"] == {"named": 9}

    def test_declaration_files_are_left_out(self, tmp_path: Path) -> None:
        pytest.importorskip("gnost._core")
        root = repo(tmp_path / "repo", files=1)
        (root / "types.d.ts").write_text("export declare const x: number;\n")
        paths = [str(p) for p in sorted(root.glob("*.ts"))]
        assert read_counts(paths, root)[1] == 1

    def test_a_repository_is_learned_and_no_source_text_is_kept(
        self, tmp_path: Path, home: Path
    ) -> None:
        pytest.importorskip("gnost._core")
        root = repo(tmp_path / "repo")
        assert learn_command.run(str(root)) == 0
        stored = ProfileStore().load().profiles
        assert "es.naming.function" in stored[0].counts.groups
        text = "".join(p.read_text() for p in home.rglob("*.json"))
        assert "totalPrice" not in text and "bad " not in text

    def test_go_files_are_left_out(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = repo(tmp_path / "repo")
        (root / "main.go").write_text("package main\n\nfunc main() {}\n")
        assert learn_command.run(str(root)) == 0
        assert ProfileStore().load().profiles[0].files == 25
        only_go = tmp_path / "only_go"
        only_go.mkdir()
        (only_go / "main.go").write_text("package main\n\nfunc main() {}\n")
        assert learn_command.run(str(only_go)) != 0
        assert "no Python, JavaScript or TypeScript files" in capsys.readouterr().err


class TestEsRules:
    def test_a_dominant_choice_becomes_a_rule_with_the_language_named(self) -> None:
        rules = derive_rules(
            merge_profiles(
                [
                    profile(
                        {
                            "es.naming.function": {"camel": 40, "snake": 1},
                            "es.errors.catch": {"empty": 30},
                            "es.libs.http": {"axios": 6},
                        }
                    )
                ]
            )
        )
        texts = [r.text for r in rules.rules]
        assert (
            "In JavaScript and TypeScript, name functions and methods in camelCase."
            in texts
        )
        assert "In JavaScript and TypeScript, for http, use axios." in texts
        assert any("`catch` blocks empty" in r.text for r in rules.conflicts)
        assert rules.languages == ("javascript",)

    def test_sizes_say_javascript_and_typescript(self) -> None:
        rules = derive_rules(
            merge_profiles([profile({"es.function.lines": {"5": 15, "20": 15}})])
        )
        assert rules.sizes and rules.sizes[0].startswith("JavaScript and TypeScript")

    def test_a_mixed_project_has_both_languages(self) -> None:
        rules = derive_rules(
            merge_profiles(
                [
                    profile(
                        {
                            "naming.function": {"snake": 30},
                            "es.naming.function": {"camel": 30},
                        }
                    )
                ]
            )
        )
        assert rules.languages == ("python", "javascript")


class TestEsSkill:
    def test_the_skill_covers_the_languages_of_the_rules(self) -> None:
        rules = derive_rules(
            merge_profiles([profile({"es.naming.function": {"camel": 30}})])
        )
        skill = StyleSkill(rules).build()
        assert "JavaScript and TypeScript" in skill.description
        assert "**/*.ts" in skill.paths and "**/*.py" not in skill.paths

    def test_a_python_only_skill_is_unchanged(self) -> None:
        rules = derive_rules(
            merge_profiles([profile({"naming.function": {"snake": 30}})])
        )
        skill = StyleSkill(rules).build()
        assert skill.paths == ("**/*.py",)
        assert "Python" in skill.description


class TestEsTooling:
    def test_prettier_tsconfig_and_module_type_are_read(self, tmp_path: Path) -> None:
        (tmp_path / "package.json").write_text(
            '{"type": "module", "prettier": {"printWidth": 100, "semi": false, "singleQuote": true}}'
        )
        (tmp_path / "tsconfig.json").write_text(
            '{\n  // strict mode\n  "compilerOptions": {"strict": true,},\n}\n'
        )
        assert read_tooling(tmp_path) == {
            "prettier_width": "100",
            "prettier_semi": "false",
            "prettier_quote": "single",
            "ts_strict": "true",
            "es_module": "module",
        }

    def test_a_prettierrc_file_is_read(self, tmp_path: Path) -> None:
        (tmp_path / ".prettierrc").write_text('{"printWidth": 80}')
        assert read_tooling(tmp_path) == {"prettier_width": "80"}

    def test_the_tooling_becomes_rules(self) -> None:
        merged = merge_profiles([profile({"es.naming.function": {"camel": 30}})])
        rules = derive_rules(
            type(merged)(
                merged.options,
                merged.cases,
                {"ts_strict": "true", "prettier_width": "100"},
                1,
            )
        )
        assert any("TypeScript runs in strict mode" in t for t in rules.tooling)
        assert any("100 characters" in t for t in rules.tooling)
