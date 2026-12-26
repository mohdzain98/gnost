"""File facts: what GNOST learns about each file, read once and shared.

`FileFacts` is the contract, `FactsStore` parses each file once per scan, and the extractor
for a language fills the contract. The route, call-graph and caution scorers read the facts
instead of parsing the file again.
"""

from gnost.facts.models import FileFacts
from gnost.facts.store import FactsStore

__all__ = ["FileFacts", "FactsStore"]
