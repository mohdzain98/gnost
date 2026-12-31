"""The Go adapter and go.mod reading. The Rust reader is replaced by fixed facts here."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Sequence

import pytest

from gnost.languages.go import GoAdapter
from gnost.languages.gomod import parse_go_mod


def _adapter(
    targets: Sequence[str] = (),
    entry_reasons: Sequence[str] = (),
    declares: Sequence[str] = (),
    generated: bool = False,
) -> GoAdapter:
    """An adapter whose core read these facts from every file."""
    facts = SimpleNamespace(
        imports=tuple((t, False) for t in targets),
        entry_reasons=tuple(entry_reasons),
        declares=tuple(declares),
        generated=generated,
    )
    adapter = GoAdapter()
    adapter.native = SimpleNamespace(read=lambda path: facts)
    return adapter


def _edges(*targets: str) -> list[tuple[str, list[str], bool]]:
    found = _adapter(targets).detect_imports("a.go", "")
    return [(e.target, e.names, e.deferred) for e in found]


class TestGoAdapter:
    def test_names_of_one_import_path_become_one_edge(self) -> None:
        assert _edges("fmt#Println", "m/store#Item", "m/store#Open") == [
            ("fmt", ["Println"], False),
            ("m/store", ["Item", "Open"], False),
        ]

    def test_same_package_names_become_one_edge_without_a_target(self) -> None:
        assert _edges("fmt#Println", "#handler", "#limit")[-1] == (
            "",
            ["handler", "limit"],
            False,
        )

    def test_an_import_without_a_matched_use_has_no_names(self) -> None:
        assert _edges("m/dot", "m/blank#init") == [
            ("m/dot", [], False),
            ("m/blank", ["init"], False),
        ]

    def test_a_path_imported_whole_and_by_name_stays_whole(self) -> None:
        assert _edges("m/store", "m/store#Item") == [("m/store", [], False)]
        assert _edges("m/store#Item", "m/store") == [("m/store", [], False)]

    def test_entry_points_and_declared_names_come_from_the_core(self) -> None:
        adapter = _adapter(
            entry_reasons=["func main in package main"], declares=["Item", "main"]
        )
        (entry,) = adapter.detect_entry_points(["main.go"])
        assert (entry.file, entry.reason) == ("main.go", "func main in package main")
        assert adapter.declared_names("main.go") == ["Item", "main"]

    def test_the_generated_flag_comes_from_the_core(self) -> None:
        assert _adapter(generated=True).is_generated("a.go") is True
        assert _adapter().is_generated("a.go") is False

    def test_a_file_the_core_cannot_read_gives_nothing(self) -> None:
        adapter = GoAdapter()
        adapter.native = SimpleNamespace(read=lambda path: None)
        assert adapter.detect_imports("a.go", "") == []
        assert adapter.detect_entry_points(["a.go"]) == []
        assert adapter.declared_names("a.go") == []
        assert adapter.is_generated("a.go") is False


def _framework(root: Path, *requirements: str) -> str | None:
    lines = "".join(f"\t{r}\n" for r in requirements)
    (root / "go.mod").write_text(f"module m\n\nrequire (\n{lines})\n")
    return GoAdapter().detect_framework_from_manifest(str(root))


@pytest.mark.parametrize(
    ("requirement", "label"),
    [
        ("github.com/gin-gonic/gin v1.10.0", "Gin"),
        ("github.com/labstack/echo/v4 v4.12.0", "Echo"),
        ("github.com/gofiber/fiber/v2 v2.52.0", "Fiber"),
        ("github.com/go-chi/chi/v5 v5.1.0", "Chi"),
        ("github.com/gorilla/mux v1.8.1", "Gorilla Mux"),
        ("google.golang.org/grpc v1.65.0", "gRPC"),
        ("github.com/spf13/cobra v1.8.1", "Cobra"),
    ],
)
def test_framework_from_go_mod(tmp_path: Path, requirement: str, label: str) -> None:
    assert _framework(tmp_path, requirement) == label


def test_the_strongest_framework_wins_whatever_the_order(tmp_path: Path) -> None:
    found = _framework(
        tmp_path, "github.com/spf13/cobra v1.8.1", "github.com/gin-gonic/gin v1.10.0"
    )
    assert found == "Gin"


def test_indirect_and_unknown_requirements_name_no_framework(tmp_path: Path) -> None:
    assert _framework(tmp_path, "github.com/gin-gonic/gin v1.10.0 // indirect") is None
    assert _framework(tmp_path, "github.com/gin-gonic/ginkgo v1.0.0") is None


def test_go_mod_files_under_testdata_and_vendor_are_not_read(tmp_path: Path) -> None:
    for folder in ("testdata", "vendor"):
        (tmp_path / folder).mkdir()
        _framework(tmp_path / folder, "github.com/gin-gonic/gin v1.10.0")
    assert GoAdapter().detect_framework_from_manifest(str(tmp_path)) is None


def test_every_module_of_a_repository_can_add_a_framework(fixture_repo) -> None:
    root = fixture_repo("go_app")
    assert GoAdapter().detect_framework_from_manifest(str(root)) == "Gin, Cobra"


# ---- go.mod ----


@pytest.mark.parametrize(
    "line",
    [
        "module example.com/a",
        "module example.com/a // Deprecated: use b",
        'module "example.com/a"',
        "module `example.com/a`",
        "module (\n\texample.com/a\n)",
        "// module example.com/no\n\r\nmodule\texample.com/a\r",
    ],
)
def test_module_line_forms(line: str) -> None:
    assert parse_go_mod(f"{line}\n\ngo 1.22\n").module == "example.com/a"


def test_a_go_mod_without_a_module_line_has_no_module() -> None:
    assert parse_go_mod("go 1.22\n").module is None
    assert parse_go_mod("module\n").module is None


def test_only_direct_requirements_are_kept() -> None:
    text = (
        "module m\n"
        "require a.com/one v1.0.0\n"
        "require(\n\ta.com/two v1.0.0\n\ta.com/three v1.0.0 // indirect\n"
        "\ta.com/four v1.0.0 // indirect; pinned\n\ta.com/five v1.0.0 // for tests\n)\n"
        "exclude (\n\ta.com/six v1.0.0\n)\n"
        "replace a.com/seven => ../seven\n"
    )
    assert parse_go_mod(text).requires == ("a.com/one", "a.com/two", "a.com/five")
