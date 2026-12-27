"""The webhook notifier, with the network replaced."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

import pytest

from shop.models import Order, OrderLine
from shop.notifications import Notifier


class FakeResponse:
    """A response that can be used in a `with` block."""

    def __enter__(self) -> FakeResponse:
        """Return the response itself."""
        return self

    def __exit__(self, *exc: object) -> None:
        """Do nothing on exit."""
        return None


@dataclass
class Capture:
    """What the fake network saw."""

    bodies: list[dict[str, int]] = field(default_factory=list)
    urls: list[str] = field(default_factory=list)


def test_the_order_is_posted_as_json(monkeypatch: pytest.MonkeyPatch) -> None:
    """Check that the order id and total are posted to the webhook URL."""
    capture = Capture()

    def fake_urlopen(request: Any, timeout: int) -> FakeResponse:
        """Record the request and return a response."""
        capture.bodies.append(json.loads(request.data))
        capture.urls.append(request.full_url)
        return FakeResponse()

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    Notifier("http://hook.test/x").send(Order(7, [OrderLine("pen", 1)], 162))
    assert capture.bodies == [{"order_id": 7, "total": 162}]
    assert capture.urls == ["http://hook.test/x"]
