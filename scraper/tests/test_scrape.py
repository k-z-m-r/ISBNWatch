"""Tests for the price scraping job, against the live stores."""

import logging
from datetime import UTC, datetime, timedelta

import httpx2
import pytest
from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from scraper.config import Settings
from scraper.scrape import PriceDrop, find_drops, latest_prices, scrape_prices
from shared.models import Book, PriceHistory, PriceInterest
from shared.models.types import Condition, StoreFront
from tests.constants import DUNE_ISBN13, UNKNOWN_ISBN

DUNE = Book(isbn=DUNE_ISBN13, title="Dune", author="Frank Herbert", imageUrl=None)


def price(
    total_cents: int,
    condition: Condition = Condition.NEW,
    timestamp: datetime | None = None,
) -> PriceHistory:
    """Make a price for Dune at eBay, all of it the price, without shipping.

    Args:
        total_cents: The price.
        condition: The book's condition.
        timestamp: When it was fetched, now by default.

    Returns:
        The price, unsaved.
    """
    return PriceHistory(
        isbn=DUNE_ISBN13,
        storeFront=StoreFront.EBAY,
        condition=condition,
        priceCents=total_cents,
        shippingCents=0,
        listingUrl=f"https://www.ebay.com/itm/{total_cents}",
        timestamp=timestamp or datetime.now(UTC),
    )


@pytest.mark.parametrize(
    ("transport", "expected"),
    [
        # Live: Dune gets a price, and the book Barnes & Noble doesn't sell is
        # skipped.
        (None, [DUNE_ISBN13]),
        # The site is down: both are skipped.
        (httpx2.MockTransport(lambda _: httpx2.Response(500)), []),
    ],
)
@pytest.mark.anyio
async def test_scrape_prices(
    session: AsyncSession,
    book: Book,
    unconfigured: Settings,
    caplog: pytest.LogCaptureFixture,
    transport: httpx2.MockTransport | None,
    expected: list[str],
) -> None:
    """Active interests get a new price, and failed or unconfigured ones are skipped."""
    caplog.set_level(logging.INFO, logger="scraper.scrape")
    session.add(
        Book(isbn=UNKNOWN_ISBN, title="Unknown", author="Unknown", imageUrl=None)
    )
    await session.commit()
    for isbn in (book.isbn, UNKNOWN_ISBN):
        session.add(
            PriceInterest(
                isbn=isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=True
            )
        )
    # eBay isn't configured, so this interest is skipped.
    session.add(PriceInterest(isbn=book.isbn, storeFront=StoreFront.EBAY, active=True))
    await session.commit()

    query = select(PriceHistory).where(
        col(PriceHistory.isbn).in_([book.isbn, UNKNOWN_ISBN])
    )
    before = (await session.exec(query)).all()
    async with httpx2.AsyncClient(transport=transport, timeout=20) as client:
        await scrape_prices(session, client, unconfigured)
    after = (await session.exec(query)).all()
    added = [price for price in after if price not in before]

    assert [price.isbn for price in added] == expected
    # Barnes & Noble only sells new books.
    assert all(price.condition == Condition.NEW for price in added)
    assert all(price.priceCents > 0 for price in added)
    assert all(price.listingUrl for price in added)
    # The run ends with a summary.
    assert "Saved" in caplog.text


@pytest.mark.parametrize(
    ("previous", "current", "dropped"),
    [
        (1299, 999, True),  # Lower.
        (1299, 1299, False),  # The same.
        (999, 1299, False),  # Higher.
    ],
)
def test_find_drops(previous: int, current: int, dropped: bool) -> None:
    """Only a total lower than the latest before it is a drop."""
    last = price(previous)
    latest = {(DUNE_ISBN13, StoreFront.EBAY, Condition.NEW): (last, DUNE)}

    drops = find_drops(latest, [price(current)])

    expected = PriceDrop(
        title="Dune",
        author="Frank Herbert",
        storeFront=StoreFront.EBAY,
        condition=Condition.NEW,
        previousCents=previous,
        currentCents=current,
        url=f"https://www.ebay.com/itm/{current}",
    )
    assert drops == ([expected] if dropped else [])


def test_find_drops_per_condition() -> None:
    """A price is only compared with the latest in its own condition."""
    latest = {(DUNE_ISBN13, StoreFront.EBAY, Condition.NEW): (price(1299), DUNE)}

    # Cheaper than new, but the first used price: nothing to compare.
    assert find_drops(latest, [price(499, Condition.USED)]) == []


@pytest.mark.anyio
async def test_latest_prices(session: AsyncSession, book: Book) -> None:
    """Each condition's newest price comes back, with its book."""
    # Newer than any price already saved, an hour apart.
    now = datetime.now(UTC)
    old_new = price(1299, Condition.NEW, now + timedelta(hours=1))
    new_new = price(1099, Condition.NEW, now + timedelta(hours=2))
    new_used = price(499, Condition.USED, now + timedelta(hours=1))
    session.add_all([old_new, new_new, new_used])
    await session.commit()

    latest = await latest_prices(session, [book.isbn])

    assert latest[(book.isbn, StoreFront.EBAY, Condition.NEW)] == (new_new, book)
    assert latest[(book.isbn, StoreFront.EBAY, Condition.USED)] == (new_used, book)
