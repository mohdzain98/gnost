"""Shared fixtures: a repository with two products and a notifier that records calls."""

from __future__ import annotations

import pytest

from shop.models import Order, Product
from shop.notifications import Notifier
from shop.repository import InMemoryRepository


class RecordingNotifier(Notifier):
    """A notifier that remembers the orders instead of posting them."""

    def __init__(self) -> None:
        """Start with nothing sent."""
        super().__init__("http://example.invalid")
        self.sent: list[Order] = []

    def send(self, order: Order) -> None:
        """Remember the order."""
        self.sent.append(order)


@pytest.fixture
def repository() -> InMemoryRepository:
    """Return a repository with a pen and a notepad."""
    return InMemoryRepository(
        [Product("pen", "Pen", 150, 10), Product("pad", "Notepad", 400, 2)]
    )


@pytest.fixture
def notifier() -> RecordingNotifier:
    """Return a notifier that records."""
    return RecordingNotifier()
