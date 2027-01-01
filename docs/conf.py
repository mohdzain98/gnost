import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gnost import __version__  # noqa: E402

project = "GNOST"
author = "Mohd Zain"
release = __version__

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.autosectionlabel",
    "sphinx_design",
]

autosectionlabel_prefix_document = True
# Only label top-level titles: analyzer_guide repeats its sub-headings per analyzer.
autosectionlabel_maxdepth = 1

templates_path = ["_templates"]
# docs/index.html is the GitHub Pages home page, not a Sphinx page: Read the Docs builds index.rst.
exclude_patterns = ["index.html", ".nojekyll"]

html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_theme_options = {
    "navigation_depth": 4,
    "collapse_navigation": False,  # every page can be expanded with its + button
    "sticky_navigation": False,  # the sidebar does not follow the page while scrolling
    "includehidden": True,
}
