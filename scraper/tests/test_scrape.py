"""Tests for the price scraping job, against the live stores."""

import httpx
import pytest
from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from scraper.config import Settings
from scraper.scrape import scrape_prices
from shared.models import Book, PriceHistory, PriceInterest
from shared.models.types import StoreFront
from tests.constants import DUNE_ISBN, UNKNOWN_ISBN

# cspell: ignore anyio


@pytest.mark.parametrize(
    ("transport", "expected"),
    [
        # Live: Dune gets a price, and the book Barnes & Noble doesn't sell is
        # skipped.
        (None, [DUNE_ISBN]),
        # The site is down: both are skipped.
        (httpx.MockTransport(lambda _: httpx.Response(500)), []),
    ],
)
@pytest.mark.anyio
async def test_scrape_prices(
    session: AsyncSession,
    book: Book,
    unconfigured: Settings,
    transport: httpx.MockTransport | None,
    expected: list[str],
) -> None:
    """Active interests get a new price, and failed or unconfigured ones are skipped."""
    await session.merge(
        Book(isbn=UNKNOWN_ISBN, title="Unknown", author="Unknown", imageUrl=None)
    )
    await session.commit()
    for isbn in (book.isbn, UNKNOWN_ISBN):
        await session.merge(
            PriceInterest(
                isbn=isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=True
            )
        )
    # eBay isn't configured, so this interest is skipped.
    await session.merge(
        PriceInterest(isbn=book.isbn, storeFront=StoreFront.EBAY, active=True)
    )
    await session.commit()

    query = select(PriceHistory).where(
        col(PriceHistory.isbn).in_([book.isbn, UNKNOWN_ISBN])
    )
    before = (await session.exec(query)).all()
    async with httpx.AsyncClient(transport=transport, timeout=20) as client:
        await scrape_prices(session, client, unconfigured)
    after = (await session.exec(query)).all()
    added = [price for price in after if price not in before]

    assert [price.isbn for price in added] == expected
    assert all(price.priceCents > 0 for price in added)
