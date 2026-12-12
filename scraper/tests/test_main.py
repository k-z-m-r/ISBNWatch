"""Tests for the scraper's schedule, against the dev database and live stores."""

import asyncio
from datetime import UTC, datetime, timedelta

import pytest
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from scraper import scrape
from scraper.config import settings
from scraper.main import next_scrape, schedule
from shared.models import Book, PriceHistory, PriceInterest
from shared.models.types import StoreFront


@pytest.mark.parametrize(
    ("now", "interval_minutes", "expected"),
    [
        # Mid-interval: the next multiple of 6 hours.
        (
            datetime(2026, 12, 12, 3, 19, tzinfo=UTC),
            360,
            datetime(2026, 12, 12, 6, tzinfo=UTC),
        ),
        # On a scrape time: the one after it.
        (
            datetime(2026, 12, 12, 6, tzinfo=UTC),
            360,
            datetime(2026, 12, 12, 12, tzinfo=UTC),
        ),
        # Late in the day: midnight the next day.
        (
            datetime(2026, 12, 12, 23, 59, tzinfo=UTC),
            360,
            datetime(2026, 12, 13, tzinfo=UTC),
        ),
        # An interval that doesn't divide a day: every 7 hours from 1970.
        (
            datetime(2026, 12, 12, 3, 19, tzinfo=UTC),
            420,
            datetime(2026, 12, 12, 8, tzinfo=UTC),
        ),
    ],
)
def test_next_scrape(now: datetime, interval_minutes: int, expected: datetime) -> None:
    """The next scrape is the next multiple of the interval since 1970, in UTC."""
    assert next_scrape(now, interval_minutes) == expected


@pytest.mark.anyio
async def test_schedule(
    monkeypatch: pytest.MonkeyPatch, session: AsyncSession, book: Book
) -> None:
    """A due scrape saves the book's price."""
    session.add(
        PriceInterest(
            isbn=book.isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=True
        )
    )
    await session.commit()

    prices = select(PriceHistory).where(PriceHistory.isbn == book.isbn)
    before = (await session.exec(prices)).all()

    # Run on the test's connection, so the run's changes are rolled back too.
    monkeypatch.setattr(scrape, "engine", session.bind)

    # Every scrape is due at once, and the first one ends the schedule.
    stop = asyncio.Event()

    async def run_then_stop() -> None:
        await scrape.run()
        stop.set()

    monkeypatch.setattr("scraper.main.run", run_then_stop)
    monkeypatch.setattr(
        "scraper.main.next_scrape", lambda now, _: now + timedelta(milliseconds=10)
    )
    await schedule(settings.SCRAPER_INTERVAL_MINUTES, stop)

    after = (await session.exec(prices)).all()
    added = [price for price in after if price not in before]
    assert len(added) == 1
    assert added[0].priceCents > 0
