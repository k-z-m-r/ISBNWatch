"""Interface for scraping book prices from a store."""

from abc import ABC, abstractmethod
from typing import NamedTuple, Self

import httpx2

from scraper.config import Settings
from scraper.scrapers.errors import BookNotFoundError, PriceScrapeError
from shared.models.types import Condition


class ScrapedPrice(NamedTuple):
    """A book's current price and shipping cost at a store, in cents, and its URL."""

    priceCents: int
    shippingCents: int
    url: str


class PriceScraper(ABC):
    """Scrapes a book's current price from one store."""

    @classmethod
    def from_settings(cls, settings: Settings) -> Self:
        """Build the scraper from the application settings.

        Scrapers that need settings, such as API keys, override this and raise
        `ScraperNotConfiguredError` when they are missing.

        Args:
            settings: The application settings.

        Returns:
            The scraper.
        """
        del settings

        return cls()

    @abstractmethod
    async def scrape(
        self, isbn: str, condition: Condition, client: httpx2.AsyncClient
    ) -> ScrapedPrice:
        """Scrape a book's current price and shipping cost in a condition.

        Only called with the conditions in the store front's
        `eligible_conditions`.

        Args:
            isbn: The book's ISBN-13.
            condition: The condition to scrape the price in.
            client: The HTTP client to make requests with.

        Returns:
            The book's current price and shipping cost.
        """
        ...

    async def _get_page_content(
        self, url: str, isbn: str, client: httpx2.AsyncClient
    ) -> str:
        """Get the text of a store's page for a book.

        Args:
            url: The page's URL.
            isbn: The book's ISBN-13.
            client: The HTTP client to make requests with.

        Returns:
            The page's text.
        """
        try:
            response = await client.get(url, follow_redirects=True)
            if response.status_code == httpx2.codes.NOT_FOUND:
                raise BookNotFoundError(isbn)
            response.raise_for_status()
        except httpx2.HTTPError as error:
            raise PriceScrapeError(f"Request for {isbn} failed") from error
        return response.text
