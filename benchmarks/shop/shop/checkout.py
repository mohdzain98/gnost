"""Checkout: turn order lines into a stored order, using the stock."""

from __future__ import annotations

import logging

from shop.errors import InvalidOrderError, OutOfStockError
from shop.models import Order, OrderLine
from shop.notifications import Notifier
from shop.pricing import line_total, order_total
from shop.repository import InMemoryRepository

logger = logging.getLogger(__name__)


class CheckoutService:
    """Places orders against a repository and tells the notifier."""

    def __init__(self, repository: InMemoryRepository, notifier: Notifier) -> None:
        """Use this repository and notifier."""
        self._repository = repository
        self._notifier = notifier

    def place_order(self, lines: list[OrderLine]) -> Order:
        """Check the lines, take the stock, store the order and notify.

        Raises InvalidOrderError, UnknownProductError or OutOfStockError.
        """
        if not lines or any(line.quantity < 1 for line in lines):
            raise InvalidOrderError(
                "an order needs lines with a quantity of at least 1"
            )
        totals = []
        for line in lines:
            product = self._repository.get_product(line.sku)
            if product.stock < line.quantity:
                raise OutOfStockError(line.sku)
            totals.append(line_total(product, line))
        for line in lines:
            self._repository.get_product(line.sku).stock -= line.quantity
        order = Order(
            self._repository.next_order_id(), list(lines), order_total(totals)
        )
        self._repository.save_order(order)
        logger.info("placed order %s", order.order_id)
        self._notifier.send(order)
        return order
