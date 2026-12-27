"""Errors raised by the shop; every one inherits from ShopError."""

from __future__ import annotations


class ShopError(Exception):
    """Base of all shop errors."""


class UnknownProductError(ShopError):
    """The SKU does not exist."""


class OutOfStockError(ShopError):
    """Not enough stock to fill an order line."""


class InvalidOrderError(ShopError):
    """The order is empty or has a line with a bad quantity."""
