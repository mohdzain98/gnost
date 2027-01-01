"""Go imports to files: the rules of the resolver, on hand-made scans (no Rust core needed)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Mapping, Sequence, Set

import pytest

from gnost.core.cycles import find_cycles
from gnost.core.flow import FlowBuilder
from gnost.core.graph import DependencyGraph
from gnost.core.resolver import ImportResolver
from gnost.languages.base import ImportEdge
from gnost.scanner.models import FileInfo, ScanResult


class Project:
    """A folder of Go files, given as {relative path: declared names}, and its go.mod files."""

    def __init__(
        self, root: Path, modules: Mapping[str, str], files: Mapping[str, Sequence[str]]
    ) -> None:
        self.root = root
        for folder, text in modules.items():
            (root / folder).mkdir(parents=True, exist_ok=True)
            (root / folder / "go.mod").write_text(text)
        self.files = [
            FileInfo(str(root / rel), "go", [], list(names))
            for rel, names in files.items()
        ]
        self.resolver = ImportResolver(str(root), self.files)

    def resolve(self, source: str, target: str, *names: str) -> List[str]:
        edge = ImportEdge(str(self.root / source), target, names=list(names))
        return [
            Path(p).relative_to(self.root).as_posix()
            for p in self.resolver.resolve(edge, "go")
        ]


FILES: Dict[str, Sequence[str]] = {
    "main.go": ["main"],
    "store/item.go": ["Item", "limit"],
    "store/open.go": ["Open", "init"],
    "store/open_windows.go": ["Open"],
}


@pytest.fixture
def shop(tmp_path: Path) -> Project:
    return Project(tmp_path, {".": "module example.com/shop\n"}, FILES)


def test_a_name_resolves_to_the_files_that_declare_it(shop: Project) -> None:
    assert shop.resolve("main.go", "example.com/shop/store", "Item") == [
        "store/item.go"
    ]
    assert shop.resolve("main.go", "example.com/shop/store", "Open") == [
        "store/open.go",
        "store/open_windows.go",
    ]


def test_an_unknown_name_is_ignored_when_another_is_found(shop: Project) -> None:
    found = shop.resolve("main.go", "example.com/shop/store", "Gone", "Item")
    assert found == ["store/item.go"]


@pytest.mark.parametrize("names", [(), ("Gone",)])
def test_without_a_known_name_the_whole_folder_is_meant(
    shop: Project, names: Sequence[str]
) -> None:
    assert shop.resolve("main.go", "example.com/shop/store", *names) == [
        "store/item.go",
        "store/open.go",
        "store/open_windows.go",
    ]


def test_a_blank_import_resolves_to_the_files_with_init(shop: Project) -> None:
    assert shop.resolve("main.go", "example.com/shop/store", "init") == [
        "store/open.go"
    ]


def test_a_blank_import_of_a_package_without_init_means_the_whole_folder(
    tmp_path: Path,
) -> None:
    """`import _ "m/all"`, where all.go only holds more blank imports."""
    files = {"main.go": [], "all/all.go": [], "all/more.go": []}
    project = Project(tmp_path, {".": "module m\n"}, files)
    assert project.resolve("main.go", "m/all", "init") == ["all/all.go", "all/more.go"]


def test_same_package_names_stay_in_the_folder_and_have_no_fallback(
    shop: Project,
) -> None:
    assert shop.resolve("store/item.go", "", "Open", "main") == [
        "store/open.go",
        "store/open_windows.go",
    ]
    assert shop.resolve("store/item.go", "", "unknown") == []


def test_same_package_names_work_without_a_go_mod(tmp_path: Path) -> None:
    project = Project(tmp_path, {}, {"a.go": ["A"], "b.go": ["B"], "x/c.go": ["C"]})
    assert project.resolve("a.go", "", "B", "C") == ["b.go"]
    assert project.resolve("a.go", "x", "C") == []


def test_standard_and_third_party_imports_resolve_to_nothing(shop: Project) -> None:
    assert shop.resolve("main.go", "fmt", "Println") == []
    assert shop.resolve("main.go", "store", "Item") == []
    assert shop.resolve("main.go", "github.com/other/store", "Item") == []


def test_a_module_path_only_matches_on_a_slash(shop: Project) -> None:
    assert shop.resolve("main.go", "example.com/shopping/store", "Item") == []


def test_the_module_path_itself_is_the_package_of_its_folder(tmp_path: Path) -> None:
    project = Project(
        tmp_path,
        {"lib": "module m.org/lib\n"},
        {"lib/lib.go": ["Run"], "lib/cmd/main.go": ["main"]},
    )
    assert project.resolve("lib/cmd/main.go", "m.org/lib", "Run") == ["lib/lib.go"]


def test_the_module_with_the_longest_path_owns_an_import(tmp_path: Path) -> None:
    project = Project(
        tmp_path,
        {".": "module m\n", "elsewhere": "module m/api\n"},
        {"main.go": [], "api/v1/a.go": ["A"], "elsewhere/v1/a.go": ["A"]},
    )
    assert project.resolve("main.go", "m/api/v1", "A") == ["elsewhere/v1/a.go"]


def test_a_folder_of_a_nested_module_is_not_part_of_the_outer_one(
    tmp_path: Path,
) -> None:
    project = Project(
        tmp_path,
        {".": "module m\n", "tools": "module other.org/tools\n"},
        {"main.go": [], "tools/gen/a.go": ["A"]},
    )
    assert project.resolve("main.go", "m/tools/gen", "A") == []
    assert project.resolve("main.go", "other.org/tools/gen", "A") == ["tools/gen/a.go"]


def test_modules_with_the_same_path_each_see_their_own_files(tmp_path: Path) -> None:
    """Folders of examples often all say `module app`."""
    files = {
        f"{n}/{rel}": names
        for n in ("one", "two")
        for rel, names in {"main.go": ["main"], "db/db.go": ["Open"]}.items()
    }
    project = Project(tmp_path, {"one": "module app\n", "two": "module app\n"}, files)
    assert project.resolve("one/main.go", "app/db", "Open") == ["one/db/db.go"]
    assert project.resolve("two/main.go", "app/db", "Open") == ["two/db/db.go"]


def test_a_go_mod_above_the_scan_root_is_not_read(tmp_path: Path) -> None:
    (tmp_path / "go.mod").write_text("module m\n")
    project = Project(
        tmp_path / "sub", {".": ""}, {"main.go": ["main"], "p/a.go": ["A"]}
    )
    (tmp_path / "sub" / "go.mod").unlink()
    fresh = ImportResolver(str(project.root), project.files)
    edge = ImportEdge(str(project.root / "main.go"), "m/sub/p", names=["A"])
    assert fresh.resolve(edge, "go") == []


# ---- cycles ----


def _scan(root: Path, imports: Mapping[str, Set[str]], language: str) -> ScanResult:
    """Files of one folder that name each other's declarations (`a.go` declares `a`)."""
    files = [
        FileInfo(
            str(root / name),
            language,
            [ImportEdge(str(root / name), "", names=sorted(uses))],
            [name.split(".")[0]],
        )
        for name, uses in imports.items()
    ]
    return ScanResult(str(root), {language: len(files)}, files, [], None)


def test_go_files_that_use_each_other_are_no_cycle(tmp_path: Path) -> None:
    scan = _scan(tmp_path, {"a.go": {"b"}, "b.go": {"a"}}, "go")
    graph = DependencyGraph.from_scan(scan)
    a, b = str(tmp_path / "a.go"), str(tmp_path / "b.go")
    assert graph.dependencies_of(a) == {b} and graph.dependencies_of(b) == {a}
    assert find_cycles(graph) == []
    assert FlowBuilder(graph, scan).build().cycles == []


def test_cycles_of_other_languages_are_still_found_beside_go(tmp_path: Path) -> None:
    scan = _scan(tmp_path, {"a.go": {"b"}, "b.go": {"a"}}, "go")
    graph = DependencyGraph.from_scan(scan)
    graph.add_edge("x.py", "y.py")
    graph.add_edge("y.py", "x.py")
    assert [c.files for c in find_cycles(graph)] == [["x.py", "y.py"]]
