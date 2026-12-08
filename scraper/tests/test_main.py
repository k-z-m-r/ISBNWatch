"""Tests for the scraper's schedule, against the dev database and live stores."""

import asyncio

import pytest
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from scraper import scrape
from scraper.config import settings
from scraper.main import schedule
from shared.models import Book, PriceHistory, PriceInterest
from shared.models.types import StoreFront


@pytest.mark.anyio
async def test_schedule(
    monkeypatch: pytest.MonkeyPatch, session: AsyncSession, book: Book
) -> None:
    """A run saves the book's price, then a set `stop` ends the schedule."""
    await session.merge(
        PriceInterest(
            isbn=book.isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=True
        )
    )
    await session.commit()

    prices = select(PriceHistory).where(PriceHistory.isbn == book.isbn)
    before = (await session.exec(prices)).all()

    # Run on the test's connection, so the run's changes are rolled back too.
    monkeypatch.setattr(scrape, "engine", session.bind)

    # Already set, so the schedule stops after its first run.
    stop = asyncio.Event()
    stop.set()
    await schedule(settings.SCRAPER_INTERVAL_MINUTES, stop)

    after = (await session.exec(prices)).all()
    added = [price for price in after if price not in before]
    assert len(added) == 1
    assert added[0].priceCents > 0
