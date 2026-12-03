"""Interface for scraping book prices from a store."""

from abc import ABC, abstractmethod

import httpx


class PriceScraper(ABC):
    """Scrapes a book's current price from one store."""

    @abstractmethod
    def scrape(self, isbn: str, client: httpx.Client) -> int:
        """Scrape a book's current price.

        Args:
            isbn: The book's ISBN-13.
            client: The HTTP client to make requests with.

        Returns:
            The book's current price in cents.
        """
        ...
