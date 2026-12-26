"""Tests for the price history routes."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from shared.models import Book, PriceHistory
from shared.models.types import Condition, StoreFront
from tests.constants import DUNE_ISBN10, DUNE_ISBN13, UNKNOWN_ISBN


def test_read_prices(client: TestClient, session: Session, book: Book) -> None:
    """Prices are grouped by store front, oldest first, with totals and links."""
    # Newer than any price already saved, so they are the last two.
    now = datetime.now(UTC)
    for minutes, price_cents, shipping_cents in [(1, 1299, 399), (0, 1099, 0)]:
        session.add(
            PriceHistory(
                isbn=book.isbn,
                storeFront=StoreFront.BARNES_AND_NOBLE,
                condition=Condition.NEW,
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
    assert store_front["condition"] == Condition.NEW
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


def test_read_prices_by_condition(
    client: TestClient, session: Session, book: Book
) -> None:
    """A store front's new and used prices are grouped apart."""
    now = datetime.now(UTC)
    for condition, price_cents in [(Condition.USED, 499), (Condition.NEW, 1099)]:
        session.add(
            PriceHistory(
                isbn=book.isbn,
                storeFront=StoreFront.EBAY,
                condition=condition,
                priceCents=price_cents,
                shippingCents=0,
                listingUrl=f"https://www.ebay.com/itm/{price_cents}",
                timestamp=now,
            )
        )
    session.commit()

    response = client.get("/prices/", params={"isbn": book.isbn})
    assert response.status_code == status.HTTP_200_OK
    groups = {
        (group["storeFront"], group["condition"]): group["prices"][-1]["priceCents"]
        for group in response.json()["storeFronts"]
        if group["storeFront"] == StoreFront.EBAY
    }
    assert groups == {
        (StoreFront.EBAY, Condition.NEW): 1099,
        (StoreFront.EBAY, Condition.USED): 499,
    }


def test_read_prices_by_isbn10(client: TestClient, book: Book) -> None:
    """Prices can be read by the book's ISBN-10."""
    response = client.get("/prices/", params={"isbn": DUNE_ISBN10})
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["isbn"] == book.isbn


def test_unknown_book(client: TestClient) -> None:
    """Prices can't be read for a book that isn't saved."""
    response = client.get("/prices/", params={"isbn": UNKNOWN_ISBN})
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.parametrize(
    ("since", "until", "expected"),
    [
        (1, None, [1, 2]),  # `since` is inclusive.
        (None, 1, [0]),  # `until` is exclusive.
        (0, 2, [0, 1]),
        (3, None, []),  # No prices in range.
    ],
)
def test_read_prices_in_range(
    client: TestClient,
    session: Session,
    book: Book,
    since: int | None,
    until: int | None,
    expected: list[int],
) -> None:
    """Only prices fetched from `since` up to, but not at, `until` are returned."""
    # Newer than any price already saved, an hour apart.
    now = datetime.now(UTC)
    for hours in range(3):
        session.add(
            PriceHistory(
                isbn=book.isbn,
                storeFront=StoreFront.BARNES_AND_NOBLE,
                condition=Condition.NEW,
                priceCents=1099,
                shippingCents=0,
                listingUrl="https://www.barnesandnoble.com/1099",
                timestamp=now + timedelta(hours=hours),
            )
        )
    session.commit()

    params = {"isbn": book.isbn}
    if since is not None:
        params["since"] = (now + timedelta(hours=since)).isoformat()
    if until is not None:
        params["until"] = (now + timedelta(hours=until)).isoformat()
    response = client.get("/prices/", params=params)
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["isbn"] == book.isbn
    timestamps = [
        datetime.fromisoformat(price["timestamp"])
        for store_front in response.json()["storeFronts"]
        for price in store_front["prices"]
    ]
    # Prices saved before this test are older than `now`, so ignore them.
    assert [timestamp for timestamp in timestamps if timestamp >= now] == [
        now + timedelta(hours=hours) for hours in expected
    ]


@pytest.mark.parametrize(
    "params",
    [
        {"since": "2026-01-02T00:00:00Z", "until": "2026-01-01T00:00:00Z"},
        {"since": "2026-01-01T00:00:00"},  # No time zone.
    ],
)
def test_read_prices_invalid_range(client: TestClient, params: dict[str, str]) -> None:
    """A range that starts after it ends, or a naive bound, is rejected."""
    response = client.get("/prices/", params={"isbn": DUNE_ISBN13} | params)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
