"""Tests for the scraper's schedule, against the dev database and live stores."""

import asyncio
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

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


@pytest.mark.anyio
async def test_schedule_follows_the_wall_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    """A scrape starts once the wall clock reaches its time, however long the wait.

    The wall clock jumps past the scrape time during the first step of the wait,
    as it does when the event loop's clock drifts from it. Re-reading it after
    each step starts the scrape then, instead of after the whole wait.
    """
    start = datetime(2026, 12, 12, 3, 0, 30, tzinfo=UTC)
    # Twice at `start` (to schedule, then to wait), then an hour later.
    readings = iter([start, start])
    later = start + timedelta(hours=1)
    monkeypatch.setattr(
        "scraper.main.datetime", SimpleNamespace(now=lambda _: next(readings, later))
    )
    monkeypatch.setattr("scraper.main.MAX_WAIT_SECONDS", 0.01)

    # The first scrape ends the schedule.
    stop = asyncio.Event()

    async def stop_on_run() -> None:
        stop.set()

    monkeypatch.setattr("scraper.main.run", stop_on_run)

    # The scrape is an hour away by the first reading: a second is ample only if
    # the schedule follows the clock's jump.
    await asyncio.wait_for(schedule(60, stop), timeout=1)
    assert stop.is_set()
