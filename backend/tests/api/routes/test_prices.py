"""Tests for the price history routes."""

from datetime import UTC, datetime, timedelta

import httpx
import pytest
from fastapi import status
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models import Book, PriceHistory
from app.models.types import StoreFront
from tests.constants import UNKNOWN_ISBN


@pytest.mark.anyio
async def test_read_prices(
    client: httpx.AsyncClient, session: AsyncSession, book: Book
) -> None:
    """Prices are grouped by store front, oldest first, with shipping and totals."""
    # Newer than any price already saved, so they are the last two.
    now = datetime.now(UTC)
    for minutes, price_cents, shipping_cents in [(1, 1299, 399), (0, 1099, 0)]:
        session.add(
            PriceHistory(
                isbn=book.isbn,
                storeFront=StoreFront.BARNES_AND_NOBLE,
                priceCents=price_cents,
                shippingCents=shipping_cents,
                timestamp=now + timedelta(minutes=minutes),
            )
        )
    await session.commit()

    response = await client.get("/prices/", params={"isbn": book.isbn})
    assert response.status_code == status.HTTP_200_OK
    (store_front,) = response.json()["storeFronts"]
    assert store_front["storeFront"] == StoreFront.BARNES_AND_NOBLE
    prices = store_front["prices"]
    assert [
        (price["priceCents"], price["shippingCents"], price["totalCents"])
        for price in prices[-2:]
    ] == [(1099, 0, 1099), (1299, 399, 1698)]
    timestamps = [datetime.fromisoformat(price["timestamp"]) for price in prices]
    assert timestamps == sorted(timestamps)


@pytest.mark.anyio
async def test_unknown_book(client: httpx.AsyncClient) -> None:
    """Prices can't be read for a book that isn't saved."""
    response = await client.get("/prices/", params={"isbn": UNKNOWN_ISBN})
    assert response.status_code == status.HTTP_404_NOT_FOUND
