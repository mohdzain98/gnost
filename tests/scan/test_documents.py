"""Notebooks, HTML and CSS: counted for `stats` and `summary`, invisible to the graph and `analyze`."""

from __future__ import annotations

import json
from pathlib import Path

from gnost.cli.commands.analysis import Analysis
from gnost.config.languages import by_language_name
from gnost.scanner.documents import is_gnost_page, is_minified, read_notebook
from gnost.scanner.loc import scan as loc_scan
from gnost.reporters.pages import MARKER


def notebook(cells: list[dict[str, object]], kernel: str = "python") -> str:
    meta = {"language_info": {"name": kernel}}
    return json.dumps({"cells": cells, "metadata": meta, "nbformat": 4})


CELLS = [
    {"cell_type": "markdown", "source": ["# Title\n", "\n", "Some prose.\n"]},
    {
        "cell_type": "code",
        "source": "import os\n\nprint(os.name)",
        "outputs": [{"text": "x"}],
    },
    {"cell_type": "raw", "source": "ignored"},
]


class TestReadNotebook:
    def test_code_cells_are_code_and_markdown_is_prose(self) -> None:
        counts = read_notebook(notebook(CELLS))
        assert counts is not None
        assert (counts.code, counts.comments, counts.blanks) == (2, 2, 2)
        assert (counts.code_cells, counts.markdown_cells) == (1, 1)
        assert counts.kernel == "python"

    def test_text_that_is_not_a_notebook_gives_none(self) -> None:
        assert read_notebook("not json") is None
        assert read_notebook('{"cells": 3}') is None
        assert read_notebook("[]") is None


def test_a_bundle_is_minified_and_a_short_file_is_not() -> None:
    assert is_minified("a{" + "color:red;" * 600 + "}\n")
    assert not is_minified("a { color: red; }\n")
    assert not is_minified("line\n" * 1000)


def test_the_page_gnost_wrote_is_recognised() -> None:
    assert is_gnost_page(f"<!doctype html>\n{MARKER}\n<html></html>")
    assert not is_gnost_page("<!doctype html>\n<html></html>")


def project(root: Path) -> Path:
    (root / "app.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (root / "a.ipynb").write_text(notebook(CELLS), encoding="utf-8")
    (root / "broken.ipynb").write_text("{oops", encoding="utf-8")
    (root / "index.html").write_text(
        "<!-- note -->\n<p>hi</p>\n\n<p>there</p>\n", encoding="utf-8"
    )
    (root / "old.htm").write_text("<p>x</p>\n", encoding="utf-8")
    (root / "site.css").write_text("/* c */\na { color: red; }\n", encoding="utf-8")
    (root / "site.min.css").write_text("a{" + "x:y;" * 900 + "}\n", encoding="utf-8")
    (root / "pages.html").write_text(
        f"<!doctype html>\n{MARKER}\n<html></html>\n", encoding="utf-8"
    )
    return root


def test_stats_count_the_three_types_next_to_the_code(tmp_path: Path) -> None:
    data = loc_scan(str(project(tmp_path)))
    names = by_language_name(data["by_language"])
    assert (
        names["Jupyter Notebook"]["files"] == 2
    )  # the broken one counts, with no lines
    assert names["Jupyter Notebook"]["code"] == 2
    assert names["HTML"]["files"] == 2 and names["HTML"]["comments"] == 1
    assert names["CSS"] == {"files": 1, "loc": 2, "code": 1, "comments": 1, "blanks": 0}
    assert names["Python"]["files"] == 1


def test_they_do_not_reach_the_code_files_that_analyze_reads(tmp_path: Path) -> None:
    project(tmp_path)
    files, _ = Analysis().collect_code_files(str(tmp_path))
    assert [Path(f).name for f in files] == ["app.py"]
