"""Scanning Go projects end to end: which files count, the graph, onboard's output, line counts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping

import pytest

from gnost.changes.snapshot import default_adapters
from gnost.cli.commands.onboard import run
from gnost.core.caution import rank_files
from gnost.core.graph import DependencyGraph
from gnost.scanner.engine import ScannerEngine
from gnost.scanner.filters import is_noise_file, is_test_file
from gnost.scanner.loc import scan as loc_scan
from gnost.scanner.models import ScanResult


def _scan(root: Path) -> ScanResult:
    return ScannerEngine(default_adapters()).scan(str(root))


def _rel(path: str, root: Path) -> str:
    return Path(path).relative_to(root).as_posix()


def test_go_files_under_vendor_and_testdata_are_noise(tmp_path: Path) -> None:
    root = str(tmp_path)
    for rel in ("vendor/x.org/a/a.go", "api/testdata/a.go", "sub/vendor/a.go"):
        assert is_noise_file(str(tmp_path / rel), root), rel
    for rel in ("api/a.go", "vendor.go", "third_party/a.go", "pkg/testdata/a.py"):
        assert not is_noise_file(str(tmp_path / rel), root), rel


def test_line_counts_include_go_without_vendor(fixture_repo) -> None:
    counted = loc_scan(str(fixture_repo("go_app")))
    paths = {Path(f["path"]).as_posix().lstrip("./") for f in counted["files"]}
    assert "cmd/server/main.go" in paths
    assert not any("vendor" in p or "testdata" in p for p in paths)
    assert counted["by_language"]["go"]["comments"] > 0


def test_scan_go_fixture(fixture_repo) -> None:
    root = fixture_repo("go_app")
    result = _scan(root)
    assert result.languages == {"go": 9}
    assert result.framework == "Gin, Cobra"
    assert [(_rel(e.file, root), e.reason) for e in result.entry_points] == [
        ("cmd/server/main.go", "func main in package main"),
        ("tools/cmd/seed/main.go", "func main in package main"),
    ]
    declares = {_rel(f.path, root): f.declares for f in result.files}
    assert declares["internal/store/memory.go"] == ["NewMemory", "memory"]
    assert declares["internal/plugins/register.go"] == ["init"]


def test_go_graph_links_packages_and_the_files_inside_them(fixture_repo) -> None:
    root = fixture_repo("go_app")
    graph = DependencyGraph.from_scan(_scan(root))
    edges = {
        _rel(node, root): sorted(_rel(d, root) for d in graph.dependencies_of(node))
        for node in graph.all_nodes()
    }
    assert edges == {
        "cmd/server/main.go": [
            "cmd/server/options.go",
            "internal/api/router.go",
            "internal/plugins/register.go",
            "internal/store/memory.go",
        ],
        "cmd/server/options.go": [],
        "internal/api/router.go": [
            "internal/api/handlers.go",
            "internal/store/store.go",
        ],
        "internal/api/handlers.go": [
            "internal/api/router.go",
            "internal/store/store.go",
        ],
        "internal/plugins/register.go": ["internal/plugins/names.go"],
        "internal/plugins/names.go": [],
        "internal/store/memory.go": ["internal/store/store.go"],
        "internal/store/store.go": [],
        "tools/cmd/seed/main.go": ["internal/store/memory.go"],
    }


def test_onboard_of_a_go_project_reports_no_cycles(fixture_repo) -> None:
    root = fixture_repo("go_app")
    run(path=str(root))
    payload = json.loads((root / ".gnost/insights.json").read_text(encoding="utf-8"))
    assert payload["cycles"] == []
    assert payload["stats"]["cycles_import_time"] == 0
    assert payload["project"]["parsers"] == {"go": "tree-sitter"}
    assert all(c["category"] != "circular_dependency" for c in payload["caution_areas"])
    for page in (".gnost/ONBOARD.md", ".gnost/flow/FLOW-full.mmd"):
        text = (root / page).read_text(encoding="utf-8")
        assert "vendor" not in text and "classDef cycle" not in text
    guide = (root / ".gnost/ONBOARD.md").read_text(encoding="utf-8")
    assert "No circular dependencies detected" in guide


def test_only_the_test_suffix_makes_a_go_file_a_test(tmp_path: Path) -> None:
    root = str(tmp_path)
    for rel in ("api/a_test.go", "test/a.go", "tests/a.go", "e2e/a.go"):
        assert is_test_file(str(tmp_path / rel), root), rel
    for rel in ("test_helpers.go", "x.test.go", "x.spec.go", "testing.go"):
        assert not is_test_file(str(tmp_path / rel), root), rel
    for rel in ("test_helpers.py", "x.test.ts", "x_test.py"):
        assert is_test_file(str(tmp_path / rel), root), rel


# ---- packages in folders that are build output in other languages ----


def _write(root: Path, files: Mapping[str, str]) -> Path:
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return root


def _scanned(root: Path) -> set[str]:
    return {_rel(f.path, root) for f in _scan(root).files}


def _counted(root: Path, **options: list[str]) -> set[str]:
    found = loc_scan(str(root), **options)["files"]
    return {Path(f["path"]).as_posix() for f in found}


OUTPUT_FOLDERS = ["build", "out", "dist", "target", "env"]


@pytest.mark.parametrize("folder", OUTPUT_FOLDERS)
def test_a_go_package_may_be_named_like_a_build_folder(
    tmp_path: Path, folder: str
) -> None:
    go = {f"{folder}/a.go": "package a\n", f"pkg/{folder}/sub/b.go": "package b\n"}
    root = _write(tmp_path, {**go, f"{folder}/skip.py": "", f"{folder}/skip.js": ""})
    assert _scanned(root) == set(go)
    assert {p for p in _counted(root) if p.endswith(".go")} == set(go)


@pytest.mark.parametrize("folder", ["build", "dist", "target", "env"])
def test_other_files_beside_such_a_go_package_stay_uncounted(
    tmp_path: Path, folder: str
) -> None:
    root = _write(tmp_path, {f"{folder}/{n}": "x\n" for n in ("a.py", "b.js", "c.css")})
    (root / folder / "a.go").write_text("package a\n")
    assert _counted(root) == {f"{folder}/a.go"}


@pytest.mark.parametrize(
    "extra",
    [
        {"build/a.go": "package a\n", ".gitignore": "build/\n"},
        {"build/a.go": "package a\n", ".gitignore": "*.go\n"},
        {".cache/build/a.go": "package a\n"},
        {"build/.tmp/a.go": "package a\n"},
        {"node_modules/x/build/a.go": "package a\n"},
        {"build/node_modules/x/a.go": "package a\n"},
        {"env/lib/a.go": "package a\n", "env/pyvenv.cfg": ""},
        {"build/vendor/x.org/a.go": "package a\n"},
        {"venv/a.go": "package a\n"},
    ],
)
def test_go_files_in_such_folders_are_left_out_when_not_project_code(
    tmp_path: Path, extra: Mapping[str, str]
) -> None:
    root = _write(tmp_path, extra)
    assert _scanned(root) == set()
    assert _counted(root) == set()


def test_an_exclude_still_covers_a_go_package_named_build(tmp_path: Path) -> None:
    root = _write(tmp_path, {"build/a.go": "package a\n"})
    assert _counted(root, exclude=["build"]) == set()
    scan = ScannerEngine(default_adapters(), exclude=["build"]).scan(str(root))
    assert scan.files == []


# ---- generated files ----


def test_a_generated_go_file_with_a_long_license_is_not_ranked(tmp_path: Path) -> None:
    license_text = "// License line.\n" * 12
    body = "package a\n\nfunc A() {}\n"
    marker = "// Code generated by protoc-gen-go. DO NOT EDIT.\n\n"
    root = _write(
        tmp_path,
        {
            "go.mod": "module m\n",
            "api.pb.go": f"{license_text}\n{marker}{body}",
            "hand.go": f"{license_text}\n{body}",
        },
    )
    scan = _scan(root)
    assert {_rel(f.path, root): f.generated for f in scan.files} == {
        "api.pb.go": True,
        "hand.go": False,
    }
    ranked = rank_files(scan, DependencyGraph.from_scan(scan), [])
    assert [_rel(s.path, root) for s in ranked] == ["hand.go"]
