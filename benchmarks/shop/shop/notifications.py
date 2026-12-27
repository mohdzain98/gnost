"""Tells another system about a placed order, over HTTP."""

from __future__ import annotations

import json
import logging
import urllib.request

from shop.models import Order

TIMEOUT_SECONDS = 5
logger = logging.getLogger(__name__)


class Notifier:
    """Posts an order to a webhook."""

    def __init__(self, webhook_url: str) -> None:
        """Remember where to post."""
        self.webhook_url = webhook_url

    def send(self, order: Order) -> None:
        """Post the order; raises OSError when the webhook cannot be reached."""
        logger.info("notifying about order %s", order.order_id)
        body = json.dumps({"order_id": order.order_id, "total": order.total_cents})
        request = urllib.request.Request(
            self.webhook_url,
            data=body.encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS):  # noqa: S310
            return
