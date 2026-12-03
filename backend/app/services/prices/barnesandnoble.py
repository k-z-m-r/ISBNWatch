"""Book prices from Barnes & Noble."""

import json
import re
from decimal import Decimal, InvalidOperation

import httpx

from app.services.prices.base import PriceScraper
from app.services.prices.errors import BookNotFoundError, PriceScrapeError

BASE_URL = "https://www.barnesandnoble.com"

_JSON_LD = re.compile(
    r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
    re.DOTALL,
)


class BarnesAndNobleScraper(PriceScraper):
    """Scrapes book prices from Barnes & Noble."""

    def scrape(self, isbn: str, client: httpx.Client) -> int:
        """Scrape a book's current price from Barnes & Noble.

        Args:
            isbn: The book's ISBN-13.
            client: The HTTP client to make requests with.

        Returns:
            The book's current price in cents.
        """
        try:
            response = client.get(f"{BASE_URL}/s/{isbn}", follow_redirects=True)
            if response.status_code == httpx.codes.NOT_FOUND:
                raise BookNotFoundError(isbn)
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise PriceScrapeError(f"Request for {isbn} failed") from error

        try:
            group = next(
                (
                    node
                    for block in _JSON_LD.findall(response.text)
                    for node in json.loads(block).get("@graph", [])
                    if node.get("@type") == "ProductGroup"
                ),
                None,
            )
            if group is None:
                raise PriceScrapeError("JSON-LD has no `ProductGroup`")
            variant = next(
                (v for v in group["hasVariant"] if v["sku"] == isbn),
                None,
            )
            if variant is None:
                raise BookNotFoundError(isbn)
            if variant["offers"]["priceCurrency"] != "USD":
                raise PriceScrapeError("Price is not in USD")
            price = Decimal(variant["offers"]["price"])
        except (
            AttributeError,
            KeyError,
            TypeError,
            InvalidOperation,
            json.JSONDecodeError,
        ) as error:
            raise PriceScrapeError("Page has unexpected JSON-LD") from error
        return int(price * 100)
