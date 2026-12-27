"""Style counts: what `PythonFactsExtractor(style=True)` reads from a file, and how counts merge."""

from __future__ import annotations

import json

import pytest

from gnost.facts import FactsStore, PythonFactsExtractor, StyleCounts, merge_counts

SAMPLE = '''"""Module doc."""
from __future__ import annotations
import logging
import requests
from typing import Optional, List
from . import sibling

MAX_SIZE = 10
timeout = 5
logger = logging.getLogger(__name__)


class MyError(Exception):
    """Custom."""


class Thing:
    """A thing.

    Args:
        x: value
    """

    def do_work(self, x: int, y) -> Optional[str]:
        try:
            print(f"{x}")
        except ValueError as e:
            raise RuntimeError("bad") from e
        except Exception:
            logger.error("%s" % x)
        return "a".format()


def camelCase(a: list[int] | None = None):
    return 1
'''


def counts(source: str = SAMPLE) -> dict[str, dict[str, int]]:
    facts = PythonFactsExtractor(style=True).extract("a.py", source)
    assert facts.style is not None
    return {g: dict(o) for g, o in facts.style.groups.items()}


class TestStyleReading:
    @pytest.mark.parametrize(
        "group, expected",
        [
            ("naming.function", {"snake": 1, "camel": 1}),
            ("naming.class", {"pascal": 2}),
            ("naming.constant", {"upper": 1, "lower": 1}),
            ("docstring.coverage", {"present": 3, "missing": 2}),
            ("docstring.style", {"google": 1, "plain": 2}),
            ("typehints.params", {"annotated": 2, "bare": 1}),
            ("typehints.returns", {"annotated": 1, "bare": 1}),
            ("typehints.optional", {"Optional": 1, "x_or_none": 1}),
            ("typehints.generics", {"builtin": 1}),
            ("errors.except", {"specific": 1, "broad": 1}),
            ("errors.raise_in_handler", {"from": 1}),
            ("errors.exception_classes", {"defined": 1}),
            ("output.channel", {"print": 1, "logging": 1}),
            ("strings.format", {"fstring": 1, "format": 1, "percent": 1}),
            ("imports.form", {"import": 2, "from": 2, "relative": 1}),
            ("imports.future_annotations", {"present": 1}),
            ("structure.top_level", {"class": 2, "function": 1}),
            ("libs.http", {"requests": 1}),
        ],
    )
    def test_counts_per_choice(self, group: str, expected: dict[str, int]) -> None:
        assert counts()[group] == expected

    def test_function_sizes_are_counted_by_value(self) -> None:
        found = counts()
        assert found["function.params"] == {"1": 1, "2": 1}  # self is not a parameter
        assert sum(found["function.lines"].values()) == 2

    def test_an_ambiguous_single_word_name_is_not_counted(self) -> None:
        assert "naming.function" not in counts("def run():\n    pass\n")

    def test_a_bare_except_and_a_plain_raise_in_a_handler(self) -> None:
        found = counts("try:\n    x()\nexcept:\n    raise ValueError('a')\n")
        assert found["errors.except"] == {"bare": 1}
        assert found["errors.raise_in_handler"] == {"plain": 1}

    def test_typing_aliases_against_builtin_generics(self) -> None:
        found = counts(
            "def f(a: List[int], b: dict[str, int]) -> Dict[str, int]: ...\n"
        )
        assert found["typehints.generics"] == {"typing": 2, "builtin": 1}

    @pytest.mark.parametrize(
        "doc, style",
        [
            ("Do it.\n\nParameters\n----------\nx : int\n", "numpy"),
            ("Do it.\n\n:param x: the value\n", "rest"),
            ("Do it.\n\nReturns:\n    a thing\n", "google"),
            ("Do it.", "plain"),
        ],
    )
    def test_docstring_styles(self, doc: str, style: str) -> None:
        found = counts(f'def do_it():\n    """{doc}"""\n')
        assert found["docstring.style"] == {style: 1}

    def test_test_files_report_their_framework_and_markers(self) -> None:
        found = counts(
            "import pytest\n\n@pytest.fixture\ndef a_thing():\n    pass\n\n"
            "@pytest.mark.parametrize('x', [1])\ndef test_x(x):\n    pass\n"
        )
        assert found["tests.framework"] == {"pytest": 1}
        assert found["tests.markers"] == {"fixture": 1, "parametrize": 1}

    def test_no_source_text_is_kept(self) -> None:
        text = json.dumps(counts())
        for secret in ("do_work", "camelCase", "Thing", "bad", "Custom"):
            assert secret not in text

    def test_it_is_only_read_when_asked_for(self) -> None:
        assert PythonFactsExtractor().extract("a.py", SAMPLE).style is None

    def test_a_file_that_does_not_parse_has_no_style(self) -> None:
        facts = PythonFactsExtractor(style=True).extract("a.py", "def (:\n")
        assert facts.has_error and facts.style is None

    def test_the_store_can_be_built_to_read_style(self) -> None:
        store = FactsStore([PythonFactsExtractor(style=True)])
        facts = store.get("a.py", SAMPLE)
        assert facts is not None and facts.style is not None


class TestStyleCounts:
    def test_the_json_form_is_sorted(self) -> None:
        one = StyleCounts({"b": {"y": 1, "x": 2}, "a": {"z": 3}})
        assert json.dumps(one.to_dict()) == '{"a": {"z": 3}, "b": {"x": 2, "y": 1}}'

    def test_counts_merge_by_adding(self) -> None:
        a = StyleCounts({"g": {"x": 2}})
        b = StyleCounts({"g": {"x": 1, "y": 4}, "h": {"z": 1}})
        merged = merge_counts([a, b])
        assert merged.to_dict() == {"g": {"x": 3, "y": 4}, "h": {"z": 1}}

    def test_merging_nothing_gives_nothing(self) -> None:
        assert merge_counts([]).to_dict() == {}

    def test_two_files_merge_to_the_sum_of_their_counts(self) -> None:
        one = PythonFactsExtractor(style=True).extract("a.py", SAMPLE).style
        assert one is not None
        double = merge_counts([one, one]).to_dict()
        assert double["naming.class"] == {"pascal": 4}
