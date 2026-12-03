"""Stores that book prices are scraped from."""

from enum import StrEnum
from typing import assert_never

from app.services.prices.barnesandnoble import BarnesAndNobleScraper
from app.services.prices.base import PriceScraper

# cspell: ignore barnesandnoble


class StoreFront(StrEnum):
    """A store that prices are fetched from."""

    BARNES_AND_NOBLE = "Barnes and Noble"

    @property
    def scraper(self) -> PriceScraper:
        """The scraper for this store."""
        match self:
            case StoreFront.BARNES_AND_NOBLE:
                return BarnesAndNobleScraper()
            case _:
                assert_never(self)
