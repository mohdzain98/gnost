"""The Rust style counts (`gnost._core`, built from gnost_core/) must equal the Python ones.

Skipped when the extension is not installed; CI builds it with maturin and runs this file.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from gnost.facts import PythonFactsExtractor

gnost_core = pytest.importorskip("gnost._core")

SNIPPETS = {
    "naming": "MAX_SIZE = 3\n_hidden = (1, 2)\nclass Cart:\n    def total_price(self): pass\n    def toCamel(self): pass\nclass lower_class: pass\n",
    "types": "from typing import List, Optional\ndef f(a: Optional[int], b: int | None, *args: List[str], **kw) -> dict[str, int | None]: ...\nx: Optional[int] = None\n",
    "docstrings": 'def a():\n    """Plain."""\ndef b():\n    """Args:\n        x: y\n    """\ndef c():\n    """Parameters\n    ----------\n    """\ndef d():\n    """:param x: y"""\ndef e():\n    ""\n',
    "errors": "try:\n    pass\nexcept:\n    raise ValueError('x')\nexcept Exception as e:\n    raise KeyError('y') from e\nexcept (A, B):\n    pass\nclass MyError(Exception): pass\n",
    "strings": 'a = f"{x:>{w}} {y}"\nb = "{}".format(1)\nc = "%s" % 1\nd = f"{f\'{z}\'}"\n',
    "output": "import logging\nlogger = logging.getLogger()\nprint('x')\nlogger.info('y')\nlog.warn('z')\n",
    "imports": "from __future__ import annotations\nimport pytest, requests.api\nfrom . import sibling\nfrom httpx import get\nimport argparse\n",
    "tests": "import pytest\n@pytest.fixture\ndef a(): ...\n@pytest.mark.parametrize('x', [1])\ndef test_b(x): ...\n",
    "async": "async def run_it(self, cls, other):\n    '''Doc.'''\n    return other\n@decorator\nasync def go():\n    pass\n",
    "crlf": "def a_b():\r\n    '''d'''\r\n    return 1\r\n\r\nx = 1\r\n",
    "blank": "\n\n   \n",
    "empty": "",
    "nested": "def outer():\n    def inner_one(a):\n        return a\n    class Inner:\n        pass\n    return inner_one\n",
    "match": "def f(x):\n    match x:\n        case 1:\n            return 'a'\n",
    "continued": "def f(a,\n      b):\n    return (a +\n            b)\n",
}


def python_counts(path: Path) -> tuple[bool, dict[str, dict[str, int]]]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    facts = PythonFactsExtractor(style=True).extract(str(path), text)
    return facts.has_error, facts.style.to_dict() if facts.style else {}


def rust_counts(path: Path) -> tuple[bool, dict[str, dict[str, int]]]:
    (raw,) = gnost_core.extract([str(path)], True)
    return raw.has_error, {
        g: dict(sorted(o.items())) for g, o in sorted((raw.style or {}).items())
    }


@pytest.mark.parametrize("name", sorted(SNIPPETS))
def test_a_snippet_gives_the_same_counts(tmp_path: Path, name: str) -> None:
    if name == "match" and sys.version_info < (3, 10):
        pytest.skip("Python 3.9 cannot parse a match statement")
    if name == "match" and sys.version_info < (3, 10):
        pytest.skip("Python 3.9 cannot parse a match statement")
    path = tmp_path / "snippet.py"
    path.write_bytes(SNIPPETS[name].encode())
    assert rust_counts(path) == python_counts(path)


@pytest.mark.parametrize(
    "raw",
    [b"def f_g():\n    return '\xff\xfe'\n", b"x = 1\x00\n", b"def (:\n"],
    ids=["bad-bytes", "null-byte", "syntax-error"],
)
def test_unreadable_or_broken_files_agree(tmp_path: Path, raw: bytes) -> None:
    path = tmp_path / "raw.py"
    path.write_bytes(raw)
    assert rust_counts(path)[0] == python_counts(path)[0]
    if not python_counts(path)[0]:
        assert rust_counts(path) == python_counts(path)


def test_a_missing_file_asks_for_the_python_fallback(tmp_path: Path) -> None:
    (raw,) = gnost_core.extract([str(tmp_path / "nope.py")], True)
    assert raw.has_error


def test_the_line_count_agrees(tmp_path: Path) -> None:
    path = tmp_path / "lines.py"
    path.write_bytes(SNIPPETS["crlf"].encode())
    (raw,) = gnost_core.extract([str(path)], False)
    assert raw.loc == PythonFactsExtractor().extract(str(path), SNIPPETS["crlf"]).loc


def test_results_keep_the_order_of_the_paths(tmp_path: Path) -> None:
    paths = []
    for index in range(20):
        path = tmp_path / f"m{index}.py"
        path.write_text("x = 1\n" * index, encoding="utf-8")
        paths.append(str(path))
    assert [raw.path for raw in gnost_core.extract(paths, True)] == paths


def test_gnost_itself_gives_the_same_counts() -> None:
    root = Path(__file__).resolve().parents[2] / "gnost"
    for path in sorted(root.rglob("*.py")):
        assert rust_counts(path) == python_counts(path), path
