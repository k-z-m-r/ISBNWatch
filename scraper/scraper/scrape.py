"""Record the current price for every active price interest."""

import asyncio
import logging
import math
import smtplib
from datetime import UTC, datetime
from email.utils import formataddr
from typing import NamedTuple

import httpx2
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.exc import IntegrityError
from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from scraper.config import Settings, settings
from scraper.db import engine
from scraper.email import open_server, send_email
from scraper.http import open_client
from scraper.scrapers.base import PriceScraper
from scraper.scrapers.ebay import DAILY_SEARCH_LIMIT
from scraper.scrapers.errors import BookNotFoundError, ScraperNotConfiguredError
from scraper.scrapers.registry import get_scraper
from shared.logging import configure_logging
from shared.models import Book, PriceHistory, PriceInterest
from shared.models.types import Condition, StoreFront

logger = logging.getLogger(__name__)

CONCURRENCY = 4

# A price's book, store front and condition: prices are only compared within one.
type PriceKey = tuple[str, StoreFront, Condition]


async def latest_prices(
    session: AsyncSession, isbns: list[str]
) -> dict[PriceKey, tuple[PriceHistory, Book]]:
    """Get the latest saved price of each of the books' store fronts and conditions.

    Each comes with its book, in the same query, so an alert can name the books
    without a query per price.

    Args:
        session: The database session.
        isbns: The books' ISBN-13s.

    Returns:
        Each latest price and its book, by the price's book, store front and
        condition.
    """
    keys = (
        col(PriceHistory.isbn),
        col(PriceHistory.storeFront),
        col(PriceHistory.condition),
    )
    latest = (
        select(PriceHistory, Book)
        .join(Book)
        .where(col(PriceHistory.isbn).in_(isbns))
        # Postgres keeps the first row of each key, so the newest.
        .ext(distinct_on(*keys))
        .order_by(*keys, col(PriceHistory.timestamp).desc())
    )
    return {
        (price.isbn, price.storeFront, price.condition): (price, book)
        for price, book in await session.exec(latest)
    }


class PriceDrop(NamedTuple):
    """A price lower than the latest before it, at its store front in its condition.

    It holds plain values, not rows, so it can be read once the session commits.
    """

    title: str
    author: str
    storeFront: StoreFront
    condition: Condition
    previousCents: int
    currentCents: int
    url: str


def find_drops(
    previous: dict[PriceKey, tuple[PriceHistory, Book]], prices: list[PriceHistory]
) -> list[PriceDrop]:
    """Find the prices whose total is lower than the latest total before them.

    A book's first price at a store front in a condition has nothing to compare
    with, so it's never a drop.

    Args:
        previous: The latest prices before these, and their books, from
            `latest_prices`.
        prices: The new prices.

    Returns:
        The drops, in the order of `prices`.
    """
    drops: list[PriceDrop] = []
    for price in prices:
        found = previous.get((price.isbn, price.storeFront, price.condition))
        if found is None:
            continue

        last, book = found
        if price.totalCents < last.totalCents:
            drops.append(
                PriceDrop(
                    title=book.title,
                    author=book.author,
                    storeFront=price.storeFront,
                    condition=price.condition,
                    previousCents=last.totalCents,
                    currentCents=price.totalCents,
                    url=price.listingUrl,
                )
            )
    return drops


async def email_drops(settings: Settings, drops: list[PriceDrop]) -> None:
    """Email a run's price drops, in one email.

    Nothing is sent without drops or without email set up. A failed send is only
    logged, since the prices are already saved.

    Args:
        settings: The application settings.
        drops: The run's drops.
    """
    # The addresses are only set with the rest of the email settings.
    sender, recipient = settings.EMAILS_FROM_EMAIL, settings.EMAILS_TO_EMAIL
    if not drops or sender is None or recipient is None:
        return

    # A paragraph per drop: the book, its store, condition and prices, then its
    # listing.
    body = "\n\n".join(
        f"{drop.title} by {drop.author}\n"
        f"{drop.storeFront} ({drop.condition}): "
        f"${drop.previousCents / 100:.2f} to ${drop.currentCents / 100:.2f}\n"
        f"{drop.url}"
        for drop in drops
    )
    try:
        with await asyncio.to_thread(open_server, settings) as server:
            await asyncio.to_thread(
                send_email,
                server,
                formataddr((settings.EMAILS_FROM_NAME or "", sender)),
                recipient,
                f"{settings.PROJECT_NAME}: Price drops",
                body,
            )
    except smtplib.SMTPException, OSError:
        logger.warning("Could not email the price drops", exc_info=True)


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

    async def scrape(
        isbn: str, store_front: StoreFront, condition: Condition
    ) -> PriceHistory | None:
        async with limits[store_front]:
            try:
                price = await scrapers[store_front].scrape(isbn, condition, client)
            except BookNotFoundError:
                logger.debug("%s doesn't sell %s %s", store_front, condition, isbn)
                return None
        logger.debug(
            "%s %s at %s is $%.2f + $%.2f shipping",
            condition,
            isbn,
            store_front,
            price.priceCents / 100,
            price.shippingCents / 100,
        )
        return PriceHistory(
            isbn=isbn,
            storeFront=store_front,
            condition=condition,
            priceCents=price.priceCents,
            shippingCents=price.shippingCents,
            listingUrl=price.url,
            timestamp=datetime.now(UTC),
        )

    active_interests = select(PriceInterest.isbn, PriceInterest.storeFront).where(
        col(PriceInterest.active)
    )
    # Each interest is scraped in every condition its store front sells.
    scrapes = [
        (isbn, StoreFront(store_front), condition)
        for isbn, store_front in await session.exec(active_interests)
        if StoreFront(store_front) in scrapers
        for condition in sorted(StoreFront(store_front).eligible_conditions)
    ]

    logger.info("Scraping %d prices at %d store fronts", len(scrapes), len(scrapers))

    # Each run makes one eBay search per eBay price.
    ebay_searches = sum(store_front is StoreFront.EBAY for _, store_front, _ in scrapes)
    runs_per_day = math.ceil(24 * 60 / settings.SCRAPER_INTERVAL_MINUTES)
    if ebay_searches * runs_per_day > DAILY_SEARCH_LIMIT:
        logger.warning(
            "%d eBay searches a run, %d runs a day, need more than eBay's %d "
            "searches a day; raise SCRAPER_INTERVAL_MINUTES",
            ebay_searches,
            runs_per_day,
            DAILY_SEARCH_LIMIT,
        )
    results = await asyncio.gather(
        *(scrape(*key) for key in scrapes),
        return_exceptions=True,
    )

    # The latest prices before this run's, to find the drops among them.
    previous = await latest_prices(session, list({isbn for isbn, _, _ in scrapes}))

    # The session isn't safe to share between tasks, so rows are only added
    # once every task has finished. Each goes in its own savepoint, so a row that
    # fails, such as one whose book was deleted during the run, only rolls back
    # itself.
    saved: list[PriceHistory] = []
    not_sold = failed = 0
    for (isbn, store_front, condition), result in zip(scrapes, results, strict=True):
        if isinstance(result, BaseException):
            # The next run tries again, so one failure isn't an error.
            logger.warning(
                "Could not scrape %s %s from %s",
                condition,
                isbn,
                store_front,
                exc_info=result,
            )
            failed += 1
        elif result is None:
            not_sold += 1
        else:
            try:
                async with session.begin_nested():
                    session.add(result)
                saved.append(result)
            except IntegrityError:
                logger.exception(
                    "Could not save the price of %s %s from %s",
                    condition,
                    isbn,
                    store_front,
                )
                failed += 1

    # Before committing, which expires the rows.
    drops = find_drops(previous, saved)
    await session.commit()
    logger.info(
        "Saved %d prices; %d not sold; %d failed; %d dropped",
        len(saved),
        not_sold,
        failed,
        len(drops),
    )
    await email_drops(settings, drops)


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
