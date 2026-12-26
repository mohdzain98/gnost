"""Placing orders."""

from __future__ import annotations

import pytest

from shop.checkout import CheckoutService
from shop.errors import InvalidOrderError, OutOfStockError, UnknownProductError
from shop.models import OrderLine
from shop.repository import InMemoryRepository
from tests.conftest import RecordingNotifier


def service(
    repository: InMemoryRepository, notifier: RecordingNotifier
) -> CheckoutService:
    """Return a checkout service over these fakes."""
    return CheckoutService(repository, notifier)


def test_an_order_takes_stock_and_notifies(
    repository: InMemoryRepository, notifier: RecordingNotifier
) -> None:
    """Check that an order takes stock and notifies."""
    order = service(repository, notifier).place_order([OrderLine("pen", 2)])
    assert order.total_cents == 324
    assert repository.get_product("pen").stock == 8
    assert notifier.sent == [order]


def test_ids_count_up(
    repository: InMemoryRepository, notifier: RecordingNotifier
) -> None:
    """Check that ids count up."""
    checkout = service(repository, notifier)
    first = checkout.place_order([OrderLine("pen", 1)])
    second = checkout.place_order([OrderLine("pen", 1)])
    assert (first.order_id, second.order_id) == (1, 2)


def test_not_enough_stock_is_refused_and_takes_nothing(
    repository: InMemoryRepository, notifier: RecordingNotifier
) -> None:
    """Check that not enough stock is refused and takes nothing."""
    with pytest.raises(OutOfStockError):
        service(repository, notifier).place_order(
            [OrderLine("pen", 1), OrderLine("pad", 3)]
        )
    assert repository.get_product("pen").stock == 10


def test_an_unknown_product_is_refused(
    repository: InMemoryRepository, notifier: RecordingNotifier
) -> None:
    """Check that an unknown product is refused."""
    with pytest.raises(UnknownProductError):
        service(repository, notifier).place_order([OrderLine("nope", 1)])


@pytest.mark.parametrize("lines", [[], [OrderLine("pen", 0)]])
def test_an_empty_order_or_a_zero_quantity_is_invalid(
    repository: InMemoryRepository, notifier: RecordingNotifier, lines: list[OrderLine]
) -> None:
    """Check that an empty order or a zero quantity is invalid."""
    with pytest.raises(InvalidOrderError):
        service(repository, notifier).place_order(lines)
