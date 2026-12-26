"""Book prices from Barnes & Noble."""

import json
import re
from decimal import Decimal, InvalidOperation
from typing import override

import httpx2

from scraper.scrapers.base import PriceScraper, ScrapedPrice
from scraper.scrapers.errors import BookNotFoundError, PriceScrapeError
from shared.models.types import Condition

BASE_URL = "https://www.barnesandnoble.com"

_JSON_LD = re.compile(
    r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
    re.DOTALL,
)


class BarnesAndNobleScraper(PriceScraper):
    """Scrapes book prices from Barnes & Noble."""

    @override
    async def scrape(
        self, isbn: str, condition: Condition, client: httpx2.AsyncClient
    ) -> ScrapedPrice:
        """Scrape a book's current price from Barnes & Noble."""
        # Barnes & Noble only sells new books.
        del condition

        # The search URL redirects to the book's page, so it's also the link.
        url = f"{BASE_URL}/s/{isbn}"
        content = await self._get_page_content(url, isbn, client)
        try:
            group = next(
                (
                    node
                    for block in _JSON_LD.findall(content)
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
        # Barnes & Noble's shipping depends on the order, so it isn't available.
        return ScrapedPrice(priceCents=int(price * 100), shippingCents=0, url=url)
