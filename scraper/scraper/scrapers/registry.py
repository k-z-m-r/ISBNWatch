"""The scraper for each store that book prices are scraped from."""

from scraper.config import Settings
from scraper.scrapers.barnesandnoble import BarnesAndNobleScraper
from scraper.scrapers.base import PriceScraper
from scraper.scrapers.ebay import EbayScraper
from shared.models.types import StoreFront

# cspell: ignore barnesandnoble

_REGISTRY: dict[StoreFront, type[PriceScraper]] = {
    StoreFront.BARNES_AND_NOBLE: BarnesAndNobleScraper,
    StoreFront.EBAY: EbayScraper,
}


def get_scraper(store_front: StoreFront, settings: Settings) -> PriceScraper:
    """Get the scraper for a store front.

    Args:
        store_front: The store to scrape.
        settings: The application settings.

    Returns:
        The store's scraper.
    """
    return _REGISTRY[store_front].from_settings(settings)
