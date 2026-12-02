"""Tests for the page scripts kept in reporters/templates/*.js and inlined into the HTML pages.

Each script must be valid JavaScript on its own, end up inside its page, and (for the analysis
report) use none of the placeholder words that the report fills in with plain text replacement.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

TEMPLATES = Path(__file__).resolve().parents[1] / "gnost" / "reporters" / "templates"
SCRIPTS = ["graph_viewer.js", "flow_3d.js", "analysis_report.js"]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node")
@pytest.mark.parametrize("name", SCRIPTS)
def test_every_page_script_is_valid_javascript(name: str) -> None:
    done = subprocess.run(
        ["node", "--check", str(TEMPLATES / name)], capture_output=True, text=True
    )
    assert done.returncode == 0, done.stderr


def test_the_report_script_uses_no_placeholder_word() -> None:
    source = Path(__file__).resolve().parents[1] / "gnost" / "reporters"
    report = (source / "analysis_html.py").read_text(encoding="utf-8")
    words = set(re.findall(r'\.replace\("([A-Z_]{4,})"', report))
    script = (TEMPLATES / "analysis_report.js").read_text(encoding="utf-8")
    assert words and not [w for w in words if w in script]


def test_the_pages_carry_their_scripts(tmp_path: Path) -> None:
    from gnost.reporters.analysis_html import render_analysis_html
    from gnost.reporters.diagram_viewer import render_viewer_html
    from gnost.reporters.flow3d import Flow3dPage

    flow = render_viewer_html('flowchart TD\n  a["x.py"]\n', "f.mmd", "graph", {})
    assert "function mindLayout(" in flow and "__APP__" not in flow
    page3d = Flow3dPage({"graph": {"nodes": ["a.py"], "edges": []}}).render()
    assert "ForceGraph3D({" in page3d and "const DATA = {" in page3d
    out = tmp_path / "analysis.html"
    render_analysis_html({"summary": {"final_score": 9.5}, "findings": []}, str(out))
    html = out.read_text(encoding="utf-8")
    assert "REPORT_SCRIPT" not in html and "function applyFilters" in html
    assert "const REPORT_SCORE = 9.50;" in html
