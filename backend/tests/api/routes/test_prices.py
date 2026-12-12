"""Tests for the price history routes."""

from datetime import UTC, datetime, timedelta

from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from shared.models import Book, PriceHistory
from shared.models.types import StoreFront
from tests.constants import DUNE_ISBN10, UNKNOWN_ISBN


def test_read_prices(client: TestClient, session: Session, book: Book) -> None:
    """Prices are grouped by store front, oldest first, with totals and links."""
    # Newer than any price already saved, so they are the last two.
    now = datetime.now(UTC)
    for minutes, price_cents, shipping_cents in [(1, 1299, 399), (0, 1099, 0)]:
        session.add(
            PriceHistory(
                isbn=book.isbn,
                storeFront=StoreFront.BARNES_AND_NOBLE,
                priceCents=price_cents,
                shippingCents=shipping_cents,
                listingUrl=f"https://www.barnesandnoble.com/{price_cents}",
                timestamp=now + timedelta(minutes=minutes),
            )
        )
    session.commit()

    response = client.get("/prices/", params={"isbn": book.isbn})
    assert response.status_code == status.HTTP_200_OK
    (store_front,) = response.json()["storeFronts"]
    assert store_front["storeFront"] == StoreFront.BARNES_AND_NOBLE
    prices = store_front["prices"]
    assert [
        (
            price["priceCents"],
            price["shippingCents"],
            price["totalCents"],
            price["listingUrl"],
        )
        for price in prices[-2:]
    ] == [
        (1099, 0, 1099, "https://www.barnesandnoble.com/1099"),
        (1299, 399, 1698, "https://www.barnesandnoble.com/1299"),
    ]
    timestamps = [datetime.fromisoformat(price["timestamp"]) for price in prices]
    assert timestamps == sorted(timestamps)
    assert all(price["id"] for price in prices)


def test_read_prices_by_isbn10(client: TestClient, book: Book) -> None:
    """Prices can be read by the book's ISBN-10."""
    response = client.get("/prices/", params={"isbn": DUNE_ISBN10})
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["isbn"] == book.isbn


def test_unknown_book(client: TestClient) -> None:
    """Prices can't be read for a book that isn't saved."""
    response = client.get("/prices/", params={"isbn": UNKNOWN_ISBN})
    assert response.status_code == status.HTTP_404_NOT_FOUND
