"""File facts: what GNOST learns about each file, read once and shared.

`FileFacts` is the contract, `FactsStore` parses each file once per scan, and the extractor
for a language fills the contract. The route, call-graph and caution scorers read the facts
instead of parsing the file again.
"""

from gnost.facts.imports import FrameworkSignals
from gnost.facts.measures import PythonMeasures, read_measures
from gnost.facts.models import FileFacts
from gnost.facts.python import PythonFactsExtractor
from gnost.facts.routes import Ref, RouteFacts, read_routes
from gnost.facts.store import FactsStore
from gnost.facts.style import StyleCounts, merge_counts, read_style
from gnost.facts.symbols import (
    MAIN,
    MODULE,
    CallRef,
    FileSymbols,
    FuncInfo,
    read_symbols,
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
    "PythonFactsExtractor",
    "PythonMeasures",
    "Ref",
    "RouteFacts",
    "StyleCounts",
    "count_lines",
    "estimated_complexity",
    "is_generated",
    "merge_counts",
    "read_measures",
    "read_routes",
    "read_style",
    "read_symbols",
]
