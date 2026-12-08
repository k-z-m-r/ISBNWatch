"""Record the current price for every active price interest."""

import logging
from datetime import UTC, datetime

import httpx
from sqlmodel import Session, col, select

from app.core.config import Settings, settings
from app.core.db import engine
from app.services.scrapers.base import PriceScraper
from app.services.scrapers.errors import (
    BookNotFoundError,
    PriceScrapeError,
    ScraperNotConfiguredError,
)
from app.services.scrapers.registry import get_scraper
from shared.models import PriceHistory, PriceInterest
from shared.models.types import StoreFront

logger = logging.getLogger(__name__)


def scrape_prices(session: Session, client: httpx.Client, settings: Settings) -> None:
    """Add a price history row for every active price interest.

    Interests at store fronts whose scraper isn't configured are skipped.

    Args:
        session: The database session to save rows with.
        client: The HTTP client to make requests with.
        settings: The application settings.
    """
    # Build the scraper of each store front that has active interests, once per
    # run.
    active_store_fronts = select(PriceInterest.storeFront).where(
        col(PriceInterest.active)
    )
    scrapers: dict[StoreFront, PriceScraper] = {}
    for store_front in map(StoreFront, session.exec(active_store_fronts.distinct())):
        try:
            scrapers[store_front] = get_scraper(store_front, settings)
        except ScraperNotConfiguredError:
            logger.warning("%s is not configured, skipping it", store_front)

    active_interests = select(PriceInterest.isbn, PriceInterest.storeFront).where(
        col(PriceInterest.active)
    )
    for isbn, store_front in session.exec(active_interests):
        scraper = scrapers.get(StoreFront(store_front))
        if scraper is None:
            continue

        try:
            price = scraper.scrape(isbn, client)
        except BookNotFoundError:
            logger.info("%s doesn't sell %s", store_front, isbn)
            continue
        except PriceScrapeError:
            logger.exception("Could not scrape %s from %s", isbn, store_front)
            continue
        logger.info(
            "%s at %s is $%d.%02d + $%d.%02d shipping",
            isbn,
            store_front,
            price.priceCents // 100,
            price.priceCents % 100,
            price.shippingCents // 100,
            price.shippingCents % 100,
        )
        session.add(
            PriceHistory(
                isbn=isbn,
                storeFront=store_front,
                priceCents=price.priceCents,
                shippingCents=price.shippingCents,
                timestamp=datetime.now(UTC),
            )
        )
    session.commit()


def main() -> None:
    """Scrape and save the current prices."""
    logging.basicConfig(level=logging.INFO)
    with Session(engine) as session, httpx.Client(timeout=20) as client:
        scrape_prices(session, client, settings)


if __name__ == "__main__":
    main()
