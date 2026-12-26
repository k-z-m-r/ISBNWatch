"""Record the current price for every active price interest."""

import asyncio
import logging
import math
from datetime import UTC, datetime

import httpx2
from sqlalchemy.exc import IntegrityError
from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from scraper.config import Settings, settings
from scraper.db import engine
from scraper.http import open_client
from scraper.scrapers.base import PriceScraper
from scraper.scrapers.ebay import DAILY_SEARCH_LIMIT
from scraper.scrapers.errors import BookNotFoundError, ScraperNotConfiguredError
from scraper.scrapers.registry import get_scraper
from shared.logging import configure_logging
from shared.models import PriceHistory, PriceInterest
from shared.models.types import Condition, StoreFront

logger = logging.getLogger(__name__)

CONCURRENCY = 4


async def scrape_prices(
    session: AsyncSession, client: httpx2.AsyncClient, settings: Settings
) -> None:
    """Add a price history row for every active price interest.

    Interests are scraped concurrently, up to `CONCURRENCY` at a time per store
    front, and saved once all of them finish, each on its own, so a price that
    can't be saved, such as one for a book deleted during the run, doesn't lose
    the others. Interests at store fronts whose scraper isn't configured are
    skipped, and an interest that fails is logged without stopping the others.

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
    for store_front in map(
        StoreFront, await session.exec(active_store_fronts.distinct())
    ):
        try:
            scrapers[store_front] = get_scraper(store_front, settings)
        except ScraperNotConfiguredError:
            logger.warning("%s is not configured, skipping it", store_front)
    limits = {store_front: asyncio.Semaphore(CONCURRENCY) for store_front in scrapers}

    async def scrape(isbn: str, store_front: StoreFront) -> PriceHistory | None:
        async with limits[store_front]:
            try:
                price = await scrapers[store_front].scrape(isbn, client)
            except BookNotFoundError:
                logger.debug("%s doesn't sell %s", store_front, isbn)
                return None
        logger.debug(
            "%s at %s is $%d.%02d + $%d.%02d shipping",
            isbn,
            store_front,
            price.priceCents // 100,
            price.priceCents % 100,
            price.shippingCents // 100,
            price.shippingCents % 100,
        )
        return PriceHistory(
            isbn=isbn,
            storeFront=store_front,
            condition=Condition.NEW,
            priceCents=price.priceCents,
            shippingCents=price.shippingCents,
            listingUrl=price.url,
            timestamp=datetime.now(UTC),
        )

    active_interests = select(PriceInterest.isbn, PriceInterest.storeFront).where(
        col(PriceInterest.active)
    )
    interests = [
        (isbn, StoreFront(store_front))
        for isbn, store_front in await session.exec(active_interests)
        if StoreFront(store_front) in scrapers
    ]

    logger.info(
        "Scraping %d active interests at %d store fronts",
        len(interests),
        len(scrapers),
    )

    # Each run makes one eBay search per active eBay interest.
    ebay_interests = sum(store_front is StoreFront.EBAY for _, store_front in interests)
    runs_per_day = math.ceil(24 * 60 / settings.SCRAPER_INTERVAL_MINUTES)
    if ebay_interests * runs_per_day > DAILY_SEARCH_LIMIT:
        logger.warning(
            "%d active eBay interests, scraped %d times a day, need more than "
            "eBay's %d searches a day; raise SCRAPER_INTERVAL_MINUTES",
            ebay_interests,
            runs_per_day,
            DAILY_SEARCH_LIMIT,
        )
    results = await asyncio.gather(
        *(scrape(isbn, store_front) for isbn, store_front in interests),
        return_exceptions=True,
    )

    # The session isn't safe to share between tasks, so rows are only added
    # once every task has finished. Each goes in its own savepoint, so a row that
    # fails, such as one whose book was deleted during the run, only rolls back
    # itself.
    saved = not_sold = failed = 0
    for (isbn, store_front), result in zip(interests, results, strict=True):
        if isinstance(result, BaseException):
            # The next run tries again, so one failure isn't an error.
            logger.warning(
                "Could not scrape %s from %s", isbn, store_front, exc_info=result
            )
            failed += 1
        elif result is None:
            not_sold += 1
        else:
            try:
                async with session.begin_nested():
                    session.add(result)
                saved += 1
            except IntegrityError:
                logger.exception(
                    "Could not save the price of %s from %s", isbn, store_front
                )
                failed += 1
    await session.commit()
    logger.info("Saved %d prices; %d not sold; %d failed", saved, not_sold, failed)


async def run() -> None:
    """Scrape and save the current prices."""
    async with AsyncSession(engine) as session, open_client() as client:
        await scrape_prices(session, client, settings)


def main() -> None:
    """Scrape and save the current prices once, outside the schedule."""
    # 1. Log in the format every service shares.
    configure_logging("scraper", settings.PROJECT_LOG_LEVEL)

    # 2. Scrape once, then close the database connections.
    async def scrape_once() -> None:
        try:
            await run()
        finally:
            await engine.dispose()

    asyncio.run(scrape_once())


if __name__ == "__main__":
    main()
