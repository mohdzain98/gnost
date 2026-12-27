"""Plain data of the shop: products, order lines and orders. Prices are whole cents."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class OrderStatus(Enum):
    """Where an order is in its life."""

    PLACED = "placed"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"


@dataclass
class Product:
    """Something for sale, with the units left in stock."""

    sku: str
    name: str
    price_cents: int
    stock: int


@dataclass(frozen=True)
class OrderLine:
    """A quantity of one product in an order."""

    sku: str
    quantity: int


@dataclass
class Order:
    """A placed order: its lines, the total charged and its status."""

    order_id: int
    lines: list[OrderLine]
    total_cents: int
    status: OrderStatus = OrderStatus.PLACED
    notes: list[str] = field(default_factory=list)
