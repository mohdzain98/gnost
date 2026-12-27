"""Prices and tax."""

from __future__ import annotations

from shop.models import OrderLine, Product
from shop.pricing import line_total, order_total, with_tax


def test_a_line_costs_price_times_quantity() -> None:
    """Check that a line costs price times quantity."""
    assert line_total(Product("pen", "Pen", 150, 10), OrderLine("pen", 3)) == 450


def test_tax_is_added_and_rounded_down() -> None:
    """Check that tax is added and rounded down."""
    assert with_tax(100) == 108
    assert with_tax(1) == 1


def test_an_order_total_includes_tax() -> None:
    """Check that an order total includes tax."""
    assert order_total([450, 400]) == 918
