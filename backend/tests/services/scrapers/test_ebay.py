"""Tests for the eBay scraper, using made-up API responses."""

from typing import Any

import httpx
import pytest

from app.core.config import settings
from app.services.scrapers.ebay import EbayScraper
from app.services.scrapers.errors import (
    BookNotFoundError,
    PriceScrapeError,
    ScraperNotConfiguredError,
)
from tests.constants import DUNE_ISBN

# cspell: ignore oauth


def ebay(
    listings: list[dict[str, Any]],
    *,
    token_status: int = 200,
    search_status: int = 200,
    urls: list[httpx.URL] | None = None,
) -> httpx.MockTransport:
    """Serve eBay's token and search endpoints.

    Args:
        listings: The listings every search returns.
        token_status: The token endpoint's status code.
        search_status: The search endpoint's status code.
        urls: If given, the URL of every request is added to it.

    Returns:
        A transport that serves both endpoints.
    """

    def handle(request: httpx.Request) -> httpx.Response:
        if urls is not None:
            urls.append(request.url)
        if request.url.path.endswith("/oauth2/token"):
            token = {"access_token": "token", "expires_in": 7200}
            return httpx.Response(token_status, json=token)
        return httpx.Response(search_status, json={"itemSummaries": listings})

    return httpx.MockTransport(handle)


def listing(price: str, shipping: str | None) -> dict[str, Any]:
    """Build a listing with one shipping option.

    Args:
        price: The item price.
        shipping: The fixed shipping cost, or `None` for calculated shipping.

    Returns:
        The listing.
    """
    if shipping is None:
        option: dict[str, Any] = {"shippingCostType": "CALCULATED"}
    else:
        option = {
            "shippingCostType": "FIXED",
            "shippingCost": {"value": shipping, "currency": "USD"},
        }
    return {
        "price": {"value": price, "currency": "USD"},
        "shippingOptions": [option],
    }


@pytest.mark.parametrize(
    ("client_id", "host"),
    [
        ("Me-App-PRD-1a2b3c4d5-6e7f8a9b", "api.ebay.com"),
        ("Me-App-SBX-1a2b3c4d5-6e7f8a9b", "api.sandbox.ebay.com"),
    ],
)
def test_scrape(client_id: str, host: str) -> None:
    """The listing with the lowest price plus shipping wins, without shipping."""
    listings = [
        listing("5.00", "10.00"),  # Cheapest item, but $15 with shipping.
        listing("8.00", "0.00"),  # $8 with free shipping: the winner.
        listing("1.00", None),  # Calculated shipping: skipped.
    ]
    urls: list[httpx.URL] = []
    scraper = EbayScraper(client_id, "secret")
    with httpx.Client(transport=ebay(listings, urls=urls)) as client:
        assert scraper.scrape(DUNE_ISBN, client) == 800
        assert scraper.scrape(DUNE_ISBN, client) == 800
    # Every request goes to the key's environment.
    assert {url.host for url in urls} == {host}
    # The token is fetched once and reused for the second search.
    assert sum(url.path.endswith("/oauth2/token") for url in urls) == 1


@pytest.mark.parametrize(
    ("transport", "error"),
    [
        (ebay([]), BookNotFoundError),  # No listings.
        (ebay([listing("1.00", None)]), BookNotFoundError),  # Only calculated.
        (ebay([], token_status=401), PriceScrapeError),  # Bad keys.
        (ebay([], search_status=500), PriceScrapeError),  # The search fails.
        (ebay([listing("free", "0.00")]), PriceScrapeError),  # Malformed price.
    ],
)
def test_scrape_errors(transport: httpx.MockTransport, error: type[Exception]) -> None:
    """Missing listings and failed or unexpected responses raise the matching error."""
    with httpx.Client(transport=transport) as client:
        with pytest.raises(error):
            EbayScraper("Me-App-PRD-1", "secret").scrape(DUNE_ISBN, client)


def test_from_settings_not_configured() -> None:
    """Without keys, the scraper can't be built."""
    unconfigured = settings.model_copy(
        update={"EBAY_CLIENT_ID": None, "EBAY_CLIENT_SECRET": None}
    )
    with pytest.raises(ScraperNotConfiguredError):
        EbayScraper.from_settings(unconfigured)
