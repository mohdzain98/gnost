"""In-memory storage for products and orders."""

from __future__ import annotations

import logging

from shop.errors import UnknownProductError
from shop.models import Order, Product

logger = logging.getLogger(__name__)


class InMemoryRepository:
    """Keeps products by SKU and orders by id; stands in for a database."""

    def __init__(self, products: list[Product] | None = None) -> None:
        """Start with the given products and no orders."""
        self._products = {p.sku: p for p in products or []}
        self._orders: dict[int, Order] = {}

    def get_product(self, sku: str) -> Product:
        """Return the product with this SKU; raise UnknownProductError when there is none."""
        try:
            return self._products[sku]
        except KeyError as error:
            raise UnknownProductError(sku) from error

    def list_products(self) -> list[Product]:
        """Return all products, by SKU."""
        return [self._products[sku] for sku in sorted(self._products)]

    def save_order(self, order: Order) -> None:
        """Store or replace an order."""
        logger.debug("saving order %s", order.order_id)
        self._orders[order.order_id] = order

    def get_order(self, order_id: int) -> Order | None:
        """Return the order with this id, or None."""
        return self._orders.get(order_id)

    def next_order_id(self) -> int:
        """Return the id the next order will get."""
        return max(self._orders, default=0) + 1
