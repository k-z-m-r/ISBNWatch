"""Record the current price of every book at every store."""

import logging
from datetime import UTC, datetime

import httpx
from sqlmodel import Session, select

from app.api.models import Book, PriceHistory
from app.core.db import engine
from app.services.prices.errors import BookNotFoundError, PriceScrapeError
from app.services.prices.storefront import StoreFront

logger = logging.getLogger(__name__)


def scrape_prices(session: Session, client: httpx.Client) -> None:
    """Add a price history row for every book at every store.

    Args:
        session: The database session to save rows with.
        client: The HTTP client to make requests with.
    """
    for book in session.exec(select(Book)):
        for store_front in StoreFront:
            try:
                price_cents = store_front.scraper.scrape(book.isbn, client)
            except BookNotFoundError:
                logger.info("%s doesn't sell %s", store_front, book.isbn)
                continue
            except PriceScrapeError:
                logger.exception("Could not scrape %s from %s", book.isbn, store_front)
                continue
            logger.info(
                "%s at %s is $%d.%02d",
                book.isbn,
                store_front,
                price_cents // 100,
                price_cents % 100,
            )
            session.add(
                PriceHistory(
                    isbn=book.isbn,
                    storeFront=store_front,
                    priceCents=price_cents,
                    timestamp=datetime.now(UTC),
                )
            )
    session.commit()


def main() -> None:
    """Scrape and save the current prices."""
    logging.basicConfig(level=logging.INFO)
    with Session(engine) as session, httpx.Client(timeout=20) as client:
        scrape_prices(session, client)


if __name__ == "__main__":
    main()
