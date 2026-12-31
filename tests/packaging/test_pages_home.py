"""The GitHub Pages home page (docs/index.html) stays out of language statistics and out of Sphinx."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_the_home_page_is_marked_as_documentation_for_the_language_bar() -> None:
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert "docs/index.html linguist-documentation" in attributes


def test_sphinx_leaves_the_home_page_out_of_the_read_the_docs_build() -> None:
    conf = (ROOT / "docs" / "conf.py").read_text(encoding="utf-8")
    assert 'exclude_patterns = ["index.html", ".nojekyll"]' in conf


def test_github_pages_has_a_home_page_that_jekyll_leaves_alone() -> None:
    assert (ROOT / "docs" / "index.html").is_file()
    assert (ROOT / "docs" / ".nojekyll").is_file()
