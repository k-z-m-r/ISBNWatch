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
        except httpx.HTTPError as error:
            raise PriceScrapeError(f"Request for {isbn} failed") from error
        if response.status_code == httpx.codes.NOT_FOUND:
            raise BookNotFoundError(isbn)
        try:
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise PriceScrapeError(f"Request for {isbn} failed") from error

        blocks = _JSON_LD.findall(response.text)
        if not blocks:
            raise PriceScrapeError("Page has no JSON-LD block")
        group = None
        for block in blocks:
            try:
                data = json.loads(block)
            except json.JSONDecodeError as error:
                raise PriceScrapeError("JSON-LD block is malformed") from error
            if not isinstance(data, dict):
                continue
            group = next(
                (
                    node
                    for node in data.get("@graph", [])
                    if node.get("@type") == "ProductGroup"
                ),
                None,
            )
            if group is not None:
                break
        if group is None:
            raise PriceScrapeError("JSON-LD has no `ProductGroup`")

        variant = next(
            (v for v in group.get("hasVariant", []) if v.get("sku") == isbn),
            None,
        )
        if variant is None:
            raise BookNotFoundError(isbn)

        offers = variant.get("offers", {})
        if offers.get("priceCurrency") != "USD":
            raise PriceScrapeError("Price is not in USD")
        try:
            price = Decimal(offers["price"])
        except (KeyError, TypeError, InvalidOperation) as error:
            raise PriceScrapeError("Variant has no valid price") from error
        return int(price * 100)
