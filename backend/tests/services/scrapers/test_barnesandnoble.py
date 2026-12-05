"""Tests for the Barnes & Noble scraper, against the live site.

These fail if Barnes & Noble changes its pages, which is the point: the
scraper needs updating when they do.
"""

import json

import httpx
import pytest

from app.models.types import StoreFront
from app.services.scrapers.errors import BookNotFoundError, PriceScrapeError
from app.services.scrapers.registry import get_scraper
from tests.constants import DUNE_ISBN, UNKNOWN_ISBN

# cspell: ignore barnesandnoble


def test_scrape() -> None:
    """A book Barnes & Noble sells has a positive price."""
    scraper = get_scraper(StoreFront.BARNES_AND_NOBLE)
    with httpx.Client(timeout=20) as client:
        assert scraper.scrape(DUNE_ISBN, client) > 0


def page(*blocks: str) -> httpx.MockTransport:
    """Serve a page with the given JSON-LD blocks.

    Args:
        *blocks: The text of each JSON-LD block.

    Returns:
        A transport that serves the page for every request.
    """
    html = "".join(
        f'<script type="application/ld+json">{block}</script>' for block in blocks
    )
    return httpx.MockTransport(lambda _: httpx.Response(200, text=html))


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
        (page(product_group(DUNE_ISBN)), BookNotFoundError),  # Another edition.
        (
            httpx.MockTransport(lambda _: httpx.Response(500)),
            PriceScrapeError,
        ),  # The site is down.
        (page(), PriceScrapeError),  # No product on the page.
        (page(product_group(UNKNOWN_ISBN, "GBP")), PriceScrapeError),  # Not USD.
        (page("{"), PriceScrapeError),  # Malformed JSON-LD.
    ],
)
def test_scrape_errors(
    transport: httpx.MockTransport | None, error: type[PriceScrapeError]
) -> None:
    """Unsold books, failed requests and unexpected pages raise the matching error."""
    scraper = get_scraper(StoreFront.BARNES_AND_NOBLE)
    with httpx.Client(transport=transport, timeout=20) as client:
        with pytest.raises(PriceScrapeError) as raised:
            scraper.scrape(UNKNOWN_ISBN, client)
    # `BookNotFoundError` is a `PriceScrapeError`, so check the exact type.
    assert raised.type is error
