"""Command line of the shop: list products and place an order."""

from __future__ import annotations

import argparse
import logging
import sys

from shop.checkout import CheckoutService
from shop.errors import ShopError
from shop.models import OrderLine, Product
from shop.notifications import Notifier
from shop.repository import InMemoryRepository

SAMPLE_PRODUCTS = [
    Product("pen", "Pen", 150, 100),
    Product("pad", "Notepad", 400, 40),
]
DEFAULT_WEBHOOK = "http://localhost:9000/orders"
logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """Return the argument parser: `list` and `order SKU QTY`."""
    parser = argparse.ArgumentParser(prog="shop")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list the products")
    order = commands.add_parser("order", help="place an order for one product")
    order.add_argument("sku")
    order.add_argument("quantity", type=int)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run a command; returns the exit code."""
    args = build_parser().parse_args(argv)
    logger.info("running %s", args.command)
    repository = InMemoryRepository(SAMPLE_PRODUCTS)
    if args.command == "list":
        for product in repository.list_products():
            sys.stdout.write(f"{product.sku}\t{product.name}\t{product.price_cents}\n")
        return 0
    service = CheckoutService(repository, Notifier(DEFAULT_WEBHOOK))
    try:
        order = service.place_order([OrderLine(args.sku, args.quantity)])
    except ShopError as error:
        sys.stderr.write(f"error: {error!r}\n")
        return 1
    sys.stdout.write(f"order {order.order_id}: {order.total_cents} cents\n")
    return 0
