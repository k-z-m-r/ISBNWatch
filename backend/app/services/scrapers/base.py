"""Interface for scraping book prices from a store."""

from abc import ABC, abstractmethod
from typing import NamedTuple, Self

import httpx

from app.core.config import Settings
from app.services.scrapers.errors import BookNotFoundError, PriceScrapeError


class ScrapedPrice(NamedTuple):
    """A book's current price and shipping cost at a store, in cents."""

    priceCents: int
    shippingCents: int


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
    def scrape(self, isbn: str, client: httpx.Client) -> ScrapedPrice:
        """Scrape a book's current price and shipping cost.

        Args:
            isbn: The book's ISBN-13.
            client: The HTTP client to make requests with.

        Returns:
            The book's current price and shipping cost.
        """
        ...

    def _get_page_content(self, url: str, isbn: str, client: httpx.Client) -> str:
        """Get the text of a store's page for a book.

        Args:
            url: The page's URL.
            isbn: The book's ISBN-13.
            client: The HTTP client to make requests with.

        Returns:
            The page's text.
        """
        try:
            response = client.get(url, follow_redirects=True)
            if response.status_code == httpx.codes.NOT_FOUND:
                raise BookNotFoundError(isbn)
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise PriceScrapeError(f"Request for {isbn} failed") from error
        return response.text
