"""File facts: what GNOST learns about each file, read once and shared.

`FileFacts` is the contract and `FactsStore` has the Rust core read each file once per scan.
The route, call-graph and caution scorers read the facts instead of parsing the file again.
"""

from gnost.facts.imports import FrameworkSignals
from gnost.facts.measures import PythonMeasures
from gnost.facts.models import FileFacts
from gnost.facts.routes import Ref, RouteFacts
from gnost.facts.store import FactsStore
from gnost.facts.style import StyleCounts, merge_counts
from gnost.facts.symbols import (
    MAIN,
    MODULE,
    CallRef,
    FileSymbols,
    FuncInfo,
)
from gnost.facts.text import count_lines, estimated_complexity, is_generated

__all__ = [
    "MAIN",
    "MODULE",
    "CallRef",
    "FactsStore",
    "FileFacts",
    "FileSymbols",
    "FrameworkSignals",
    "FuncInfo",
    "PythonMeasures",
    "Ref",
    "RouteFacts",
    "StyleCounts",
    "count_lines",
    "estimated_complexity",
    "is_generated",
    "merge_counts",
]
