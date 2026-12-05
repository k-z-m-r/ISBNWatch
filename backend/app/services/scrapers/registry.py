"""The scraper for each store that book prices are scraped from."""

from typing import assert_never

from app.models.types import StoreFront
from app.services.scrapers.barnesandnoble import BarnesAndNobleScraper
from app.services.scrapers.base import PriceScraper

# cspell: ignore barnesandnoble


def get_scraper(store_front: StoreFront) -> PriceScraper:
    """Get the scraper for a store front.

    Args:
        store_front: The store to scrape.

    Returns:
        The store's scraper.
    """
    match store_front:
        case StoreFront.BARNES_AND_NOBLE:
            return BarnesAndNobleScraper()
        case _:
            assert_never(store_front)
