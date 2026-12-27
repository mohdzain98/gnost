"""The project's own agent instructions are found by name, and GNOST's own files are not."""

from __future__ import annotations

from pathlib import Path

from gnost.skills import OwnRule, find_own_rules


def make(root: Path, *names: str) -> Path:
    for name in names:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x", encoding="utf-8")
    return root


def test_finds_instruction_files_rules_and_skills(tmp_path: Path) -> None:
    root = make(
        tmp_path,
        "CLAUDE.md",
        ".claude/rules/python-style.md",
        ".claude/skills/fastapi/SKILL.md",
        ".agents/skills/handoff/SKILL.md",
    )
    assert find_own_rules(root) == (
        OwnRule("CLAUDE.md", "instructions"),
        OwnRule(".claude/rules/python-style.md", "rule"),
        OwnRule(".claude/skills/fastapi", "skill"),
        OwnRule(".agents/skills/handoff", "skill"),
    )


def test_leaves_out_the_files_gnost_wrote(tmp_path: Path) -> None:
    root = make(
        tmp_path,
        ".claude/rules/gnost-quality.md",
        ".claude/skills/gnost-project/SKILL.md",
        ".claude/rules/mine.md",
    )
    assert [r.path for r in find_own_rules(root)] == [".claude/rules/mine.md"]


def test_a_project_without_any_gives_nothing(tmp_path: Path) -> None:
    assert find_own_rules(tmp_path) == ()


def test_the_order_is_the_same_every_time(tmp_path: Path) -> None:
    root = make(tmp_path, ".claude/rules/b.md", ".claude/rules/a.md", "AGENTS.md")
    first = find_own_rules(root)
    assert first == find_own_rules(root)
    assert [r.path for r in first] == [
        "AGENTS.md",
        ".claude/rules/a.md",
        ".claude/rules/b.md",
    ]


def test_a_folder_named_like_a_rule_file_is_not_one(tmp_path: Path) -> None:
    (tmp_path / "CLAUDE.md").mkdir()
    assert find_own_rules(tmp_path) == ()
