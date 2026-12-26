"""Book prices from eBay, through its Browse API."""

import asyncio
import logging
import time
from typing import Self, override

import httpx2

from scraper.config import Settings
from scraper.scrapers.base import PriceScraper, ScrapedPrice
from scraper.scrapers.errors import (
    BookNotFoundError,
    PriceScrapeError,
    ScraperNotConfiguredError,
)
from shared.models.types import Condition

logger = logging.getLogger(__name__)

PRODUCTION_URL = "https://api.ebay.com"
SANDBOX_URL = "https://api.sandbox.ebay.com"

# eBay's default daily limit on Browse API searches:
# https://developer.ebay.com/develop/get-started/api-call-limits
DAILY_SEARCH_LIMIT = 5_000

_SCOPE = "https://api.ebay.com/oauth/api_scope"

# eBay's condition IDs in each condition, best first:
# https://developer.ebay.com/api-docs/sell/static/metadata/condition-id-values.html
_CONDITION_IDS = {
    Condition.NEW: ["1000"],
    # Like New, Very Good, Good and Acceptable.
    Condition.USED: ["2750", "4000", "5000", "6000"],
}


class EbayScraper(PriceScraper):
    """Scrapes book prices from eBay.

    The listing chosen is the fixed-price one in the best eBay condition found
    for the condition asked for, and the lowest price plus shipping in that eBay
    condition. Its price without shipping and its URL are returned. Listings
    without a fixed shipping cost are skipped, since their cost can't be
    compared.
    """

    def __init__(self, client_id: str, client_secret: str) -> None:
        """Set up the scraper with an eBay application's keys.

        Args:
            client_id: The application's client ID (App ID).
            client_secret: The application's client secret (Cert ID).
        """
        self._client_id = client_id
        self._client_secret = client_secret

        # Sandbox client secrets start with "SBX"; Production ones with "PRD".
        self._base_url = (
            SANDBOX_URL if client_secret.startswith("SBX") else PRODUCTION_URL
        )

        self._token: str | None = None
        self._token_expires_at = 0.0
        self._token_lock = asyncio.Lock()

    @classmethod
    @override
    def from_settings(cls, settings: Settings) -> Self:
        """Build the scraper from the eBay settings.

        Args:
            settings: The application settings.

        Returns:
            The scraper.
        """
        if settings.EBAY_CLIENT_ID is None or settings.EBAY_CLIENT_SECRET is None:
            raise ScraperNotConfiguredError("eBay keys are not set")

        return cls(
            settings.EBAY_CLIENT_ID, settings.EBAY_CLIENT_SECRET.get_secret_value()
        )

    @override
    async def scrape(
        self, isbn: str, condition: Condition, client: httpx2.AsyncClient
    ) -> ScrapedPrice:
        """Scrape a book's current price from eBay."""
        condition_ids = _CONDITION_IDS[condition]
        try:
            token = await self._get_token(client)
            response = await client.get(
                f"{self._base_url}/buy/browse/v1/item_summary/search",
                params={
                    "gtin": isbn,
                    "filter": (
                        f"conditionIds:{{{'|'.join(condition_ids)}}},"
                        "buyingOptions:{FIXED_PRICE},"
                        "deliveryCountry:US,"
                        "priceCurrency:USD"
                    ),
                    # Cheapest first, so the cheapest listings are in the page.
                    "sort": "price",
                    "limit": 200,
                },
                headers={
                    "Authorization": f"Bearer {token}",
                    "X-EBAY-C-MARKETPLACE-ID": "EBAY_US",
                },
            )
            response.raise_for_status()

            # Pair each listing's eBay condition, best first, and price plus
            # cheapest fixed shipping with the price, shipping and URL alone.
            offers: list[tuple[int, float, float, float, str]] = []
            for listing in response.json().get("itemSummaries", []):
                shipping = [
                    float(option["shippingCost"]["value"])
                    for option in listing.get("shippingOptions", [])
                    if option["shippingCostType"] == "FIXED"
                ]

                if shipping and listing.get("conditionId") in condition_ids:
                    rank = condition_ids.index(listing["conditionId"])
                    price = float(listing["price"]["value"])
                    cheapest = min(shipping)
                    offers.append(
                        (rank, price + cheapest, price, cheapest, listing["itemWebUrl"])
                    )
        except httpx2.HTTPError as error:
            raise PriceScrapeError(f"Request for {isbn} failed") from error
        # `ValueError` covers both malformed numbers and malformed JSON.
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            raise PriceScrapeError("Response has unexpected data") from error

        if not offers:
            raise BookNotFoundError(isbn)

        _, _, price, cheapest, url = min(offers)
        return ScrapedPrice(
            priceCents=round(price * 100),
            shippingCents=round(cheapest * 100),
            url=url,
        )

    async def _get_token(self, client: httpx2.AsyncClient) -> str:
        """Get an application token, reusing it until shortly before it expires.

        Concurrent searches wait for one token request instead of each making
        their own.

        Args:
            client: The HTTP client to make requests with.

        Returns:
            The token.
        """
        async with self._token_lock:
            if self._token is not None and time.monotonic() < self._token_expires_at:
                return self._token

            response = await client.post(
                f"{self._base_url}/identity/v1/oauth2/token",
                auth=(self._client_id, self._client_secret),
                data={"grant_type": "client_credentials", "scope": _SCOPE},
            )
            response.raise_for_status()

            body = response.json()
            token: str = body["access_token"]
            self._token = token

            # Renew a minute early, so a token never expires mid-request.
            self._token_expires_at = time.monotonic() + body["expires_in"] - 60

            logger.debug("Got a new eBay token")
            return token
