"""Tests for the eBay scraper, using made-up API responses."""

import asyncio
from typing import Any

import httpx
import pytest

from scraper.config import Settings
from scraper.scrapers.base import ScrapedPrice
from scraper.scrapers.ebay import EbayScraper
from scraper.scrapers.errors import (
    BookNotFoundError,
    PriceScrapeError,
    ScraperNotConfiguredError,
)
from tests.constants import DUNE_ISBN13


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
    """Build a listing with one shipping option, at a URL made from its price.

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
        "itemWebUrl": f"https://www.ebay.com/itm/{price}",
    }


def without_url(listing: dict[str, Any]) -> dict[str, Any]:
    """Remove a listing's URL.

    Args:
        listing: The listing.

    Returns:
        A copy of the listing without `itemWebUrl`.
    """
    return {key: value for key, value in listing.items() if key != "itemWebUrl"}


@pytest.mark.parametrize(
    ("client_secret", "host"),
    [("PRD-secret", "api.ebay.com"), ("SBX-secret", "api.sandbox.ebay.com")],
)
@pytest.mark.anyio
async def test_scrape(client_secret: str, host: str) -> None:
    """The listing with the lowest price plus shipping wins, without shipping."""
    listings = [
        listing("5.00", "10.00"),  # Cheapest item, but $15 with shipping.
        listing("8.00", "0.00"),  # $8 with free shipping: the winner.
        listing("1.00", None),  # Calculated shipping: skipped.
    ]
    urls: list[httpx.URL] = []
    scraper = EbayScraper("id", client_secret)
    async with httpx.AsyncClient(transport=ebay(listings, urls=urls)) as client:
        prices = await asyncio.gather(
            scraper.scrape(DUNE_ISBN13, client), scraper.scrape(DUNE_ISBN13, client)
        )
    assert prices == [ScrapedPrice(800, 0, "https://www.ebay.com/itm/8.00")] * 2
    # Every request goes to the key's environment.
    assert {url.host for url in urls} == {host}
    # The token is fetched once and shared by both concurrent searches.
    assert sum(url.path.endswith("/oauth2/token") for url in urls) == 1


@pytest.mark.parametrize(
    ("transport", "error"),
    [
        (ebay([]), BookNotFoundError),  # No listings.
        (ebay([listing("1.00", None)]), BookNotFoundError),  # Only calculated.
        (ebay([], token_status=401), PriceScrapeError),  # Bad keys.
        (ebay([], search_status=500), PriceScrapeError),  # The search fails.
        (ebay([listing("free", "0.00")]), PriceScrapeError),  # Malformed price.
        (
            ebay([without_url(listing("1.00", "0.00"))]),
            PriceScrapeError,
        ),  # No URL.
    ],
)
@pytest.mark.anyio
async def test_scrape_errors(
    transport: httpx.MockTransport, error: type[Exception]
) -> None:
    """Missing listings and failed or unexpected responses raise the matching error."""
    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(error):
            await EbayScraper("id", "PRD-secret").scrape(DUNE_ISBN13, client)


def test_from_settings_not_configured(unconfigured: Settings) -> None:
    """Without keys, the scraper can't be built."""
    with pytest.raises(ScraperNotConfiguredError):
        EbayScraper.from_settings(unconfigured)
