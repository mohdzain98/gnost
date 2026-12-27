"""Prices: what a line and a whole order cost, in cents, with tax."""

from __future__ import annotations

from collections.abc import Iterable

from shop.models import OrderLine, Product

TAX_PERCENT = 8


def line_total(product: Product, line: OrderLine) -> int:
    """Return the price of one order line before tax."""
    return product.price_cents * line.quantity


def with_tax(amount_cents: int) -> int:
    """Return the amount plus tax, rounded down to a whole cent."""
    return amount_cents + amount_cents * TAX_PERCENT // 100


def order_total(totals: Iterable[int]) -> int:
    """Return the tax-inclusive total of the line totals."""
    return with_tax(sum(totals))
