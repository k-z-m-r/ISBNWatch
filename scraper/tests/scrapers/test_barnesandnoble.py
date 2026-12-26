"""Tests for the Barnes & Noble scraper, against the live site.

These fail if Barnes & Noble changes its pages, which is the point: the
scraper needs updating when they do.
"""

import json

import httpx2
import pytest

from scraper.http import open_client
from scraper.scrapers.barnesandnoble import BASE_URL, BarnesAndNobleScraper
from scraper.scrapers.errors import BookNotFoundError, PriceScrapeError
from shared.models.types import Condition
from tests.constants import DUNE_ISBN13, UNKNOWN_ISBN


@pytest.mark.anyio
async def test_scrape() -> None:
    """A book Barnes & Noble sells has a positive price and a link to it."""
    scraper = BarnesAndNobleScraper()
    async with open_client() as client:
        price = await scraper.scrape(DUNE_ISBN13, Condition.NEW, client)
    assert price.priceCents > 0
    assert price.shippingCents == 0
    assert price.url == f"{BASE_URL}/s/{DUNE_ISBN13}"


def page(*blocks: str) -> httpx2.MockTransport:
    """Serve a page with the given JSON-LD blocks.

    Args:
        *blocks: The text of each JSON-LD block.

    Returns:
        A transport that serves the page for every request.
    """
    html = "".join(
        f'<script type="application/ld+json">{block}</script>' for block in blocks
    )
    return httpx2.MockTransport(lambda _: httpx2.Response(200, text=html))


def product_group(sku: str, currency: str = "USD") -> str:
    """Build a JSON-LD block for a product with one variant.

    Args:
        sku: The variant's ISBN.
        currency: The variant's price currency.

    Returns:
        The block's text.
    """
    variant = {"sku": sku, "offers": {"priceCurrency": currency, "price": "9.99"}}
    return json.dumps({"@graph": [{"@type": "ProductGroup", "hasVariant": [variant]}]})


@pytest.mark.parametrize(
    ("transport", "error"),
    [
        (None, BookNotFoundError),  # Live: an ISBN Barnes & Noble doesn't sell.
        (page(product_group(DUNE_ISBN13)), BookNotFoundError),  # Another edition.
        (
            httpx2.MockTransport(lambda _: httpx2.Response(500)),
            PriceScrapeError,
        ),  # The site is down.
        (page(), PriceScrapeError),  # No product on the page.
        (page(product_group(UNKNOWN_ISBN, "GBP")), PriceScrapeError),  # Not USD.
        (page("{"), PriceScrapeError),  # Malformed JSON-LD.
    ],
)
@pytest.mark.anyio
async def test_scrape_errors(
    transport: httpx2.MockTransport | None, error: type[Exception]
) -> None:
    """Unsold books, failed requests and unexpected pages raise the matching error."""
    scraper = BarnesAndNobleScraper()
    async with httpx2.AsyncClient(transport=transport, timeout=20) as client:
        with pytest.raises(error):
            await scraper.scrape(UNKNOWN_ISBN, Condition.NEW, client)
