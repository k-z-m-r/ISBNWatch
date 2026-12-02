"""Interface for fetching book prices from a store."""

from abc import ABC, abstractmethod

import httpx


class PriceFetcher(ABC):
    """Fetches a book's current price from one store."""

    @abstractmethod
    def fetch(self, isbn: str, client: httpx.Client) -> int:
        """Fetch a book's current price.

        Args:
            isbn: The book's ISBN-13.
            client: The HTTP client to make requests with.

        Returns:
            The book's current price in cents.
        """
        ...
