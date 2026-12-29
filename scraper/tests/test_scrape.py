"""Tests for the price scraping job, against the live stores."""

import logging
from datetime import UTC, datetime, timedelta

import httpx2
import pytest
from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from scraper.config import Settings
from scraper.scrape import (
    PriceDrop,
    email_drops,
    find_drops,
    latest_prices,
    scrape_prices,
)
from shared.models import Book, PriceHistory, PriceInterest
from shared.models.types import Condition, StoreFront
from tests.constants import DUNE_ISBN13, UNKNOWN_ISBN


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
@pytest.mark.anyio
async def test_find_drops(
    book: Book, previous: int, current: int, dropped: bool
) -> None:
    """Only a total lower than the latest before it is a drop."""
    last, new = (
        PriceHistory(
            isbn=book.isbn,
            storeFront=StoreFront.EBAY,
            condition=Condition.NEW,
            priceCents=cents,
            shippingCents=0,
            listingUrl=f"https://www.ebay.com/itm/{cents}",
            timestamp=datetime.now(UTC),
        )
        for cents in (previous, current)
    )

    drops = find_drops(
        {(book.isbn, StoreFront.EBAY, Condition.NEW): (last, book)}, [new]
    )

    expected = PriceDrop(
        title=book.title,
        author=book.author,
        storeFront=StoreFront.EBAY,
        condition=Condition.NEW,
        previousCents=previous,
        currentCents=current,
        url=f"https://www.ebay.com/itm/{current}",
    )
    assert drops == ([expected] if dropped else [])


@pytest.mark.anyio
async def test_find_drops_per_condition(book: Book) -> None:
    """A price is only compared with the latest in its own condition."""
    new, used = (
        PriceHistory(
            isbn=book.isbn,
            storeFront=StoreFront.EBAY,
            condition=condition,
            priceCents=cents,
            shippingCents=0,
            listingUrl=f"https://www.ebay.com/itm/{cents}",
            timestamp=datetime.now(UTC),
        )
        for condition, cents in [(Condition.NEW, 1299), (Condition.USED, 499)]
    )

    # Cheaper than new, but the first used price: nothing to compare.
    latest = {(book.isbn, StoreFront.EBAY, Condition.NEW): (new, book)}
    assert find_drops(latest, [used]) == []


@pytest.mark.anyio
async def test_latest_prices(session: AsyncSession, book: Book) -> None:
    """Each condition's newest price comes back, with its book."""
    # Newer than any price already saved, an hour apart.
    now = datetime.now(UTC)
    old_new, new_new, new_used = (
        PriceHistory(
            isbn=book.isbn,
            storeFront=StoreFront.EBAY,
            condition=condition,
            priceCents=cents,
            shippingCents=0,
            listingUrl=f"https://www.ebay.com/itm/{cents}",
            timestamp=now + timedelta(hours=hours),
        )
        for condition, cents, hours in [
            (Condition.NEW, 1299, 1),
            (Condition.NEW, 1099, 2),
            (Condition.USED, 499, 1),
        ]
    )
    session.add_all([old_new, new_new, new_used])
    await session.commit()

    latest = await latest_prices(session, [book.isbn])

    assert latest[(book.isbn, StoreFront.EBAY, Condition.NEW)] == (new_new, book)
    assert latest[(book.isbn, StoreFront.EBAY, Condition.USED)] == (new_used, book)


@pytest.mark.anyio
async def test_email_drops(
    mailpit: Settings, inbox: httpx2.AsyncClient, marker: str
) -> None:
    """A run's drops all go in one email, each with its store, prices and listing."""
    drops = [
        PriceDrop(
            title=marker,
            author="Frank Herbert",
            storeFront=StoreFront.EBAY,
            condition=Condition.USED,
            previousCents=1299,
            currentCents=999,
            url="https://www.ebay.com/itm/999",
        ),
        PriceDrop(
            title=marker,
            author="Frank Herbert",
            storeFront=StoreFront.BARNES_AND_NOBLE,
            condition=Condition.NEW,
            previousCents=1899,
            currentCents=1599,
            url="https://www.barnesandnoble.com/s/1599",
        ),
    ]
    await email_drops(mailpit, drops)

    search = await inbox.get("/search", params={"query": marker})
    (found,) = search.json()["messages"]
    email = (await inbox.get(f"/message/{found['ID']}")).json()

    assert email["Subject"] == f"{mailpit.PROJECT_NAME}: Price drops"
    assert "eBay (Used): $12.99 to $9.99" in email["Text"]
    assert "Barnes and Noble (New): $18.99 to $15.99" in email["Text"]
    assert "https://www.ebay.com/itm/999" in email["Text"]


@pytest.mark.anyio
async def test_email_drops_fails(
    mailpit: Settings, caplog: pytest.LogCaptureFixture
) -> None:
    """A send that fails is logged, without failing the run."""
    unreachable = mailpit.model_copy(update={"SMTP_HOST": "nowhere.invalid"})
    drop = PriceDrop(
        title="Dune",
        author="Frank Herbert",
        storeFront=StoreFront.EBAY,
        condition=Condition.NEW,
        previousCents=1299,
        currentCents=999,
        url="https://www.ebay.com/itm/999",
    )

    await email_drops(unreachable, [drop])

    assert "Could not email the price drops" in caplog.text
