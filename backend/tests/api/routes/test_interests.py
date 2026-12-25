"""Tests for the price interest routes."""

from uuid import UUID, uuid7

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from shared.models import Book
from shared.models.interests import PriceInterest
from shared.models.types import StoreFront
from tests.constants import DUNE_ISBN10, DUNE_ISBN13, UNKNOWN_ISBN


def test_create_interests(client: TestClient, session: Session, book: Book) -> None:
    """Repeated store fronts are collapsed, and inactive interests replaced."""
    request = {
        "isbn": book.isbn,
        "storeFronts": [StoreFront.BARNES_AND_NOBLE] * 2,
    }
    response = client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_201_CREATED
    (interest,) = response.json()
    assert interest["isbn"] == book.isbn
    assert interest["storeFront"] == StoreFront.BARNES_AND_NOBLE
    assert interest["active"]

    saved = session.get(PriceInterest, UUID(interest["id"]))
    assert saved is not None
    saved.active = False
    session.commit()

    response = client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_201_CREATED
    (replacement,) = response.json()
    assert replacement["active"]
    assert replacement["id"] != interest["id"]


def test_unknown_book(client: TestClient) -> None:
    """Interests can't be added for a book that isn't saved."""
    request = {
        "isbn": UNKNOWN_ISBN,
        "storeFronts": [StoreFront.BARNES_AND_NOBLE],
    }
    response = client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({"isbn": DUNE_ISBN13}, [StoreFront.BARNES_AND_NOBLE, StoreFront.EBAY]),
        ({"isbn": DUNE_ISBN10}, [StoreFront.BARNES_AND_NOBLE, StoreFront.EBAY]),
        ({"isbn": DUNE_ISBN13, "active": True}, [StoreFront.BARNES_AND_NOBLE]),
        ({"isbn": DUNE_ISBN13, "active": False}, [StoreFront.EBAY]),
    ],
)
def test_read_interests(
    client: TestClient,
    session: Session,
    book: Book,
    params: dict[str, str | bool],
    expected: list[StoreFront],
) -> None:
    """Interests can be filtered by book and by whether they're active."""
    # Track Dune at Barnes & Noble, but not at eBay.
    session.add(
        PriceInterest(
            isbn=book.isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=True
        )
    )
    session.add(PriceInterest(isbn=book.isbn, storeFront=StoreFront.EBAY, active=False))
    session.commit()

    response = client.get("/interests/", params={**params, "sort": "storeFront"})
    assert response.status_code == status.HTTP_200_OK
    page = response.json()
    assert page["count"] == len(expected)
    assert [interest["storeFront"] for interest in page["items"]] == expected
    assert all(interest["isbn"] == book.isbn for interest in page["items"])


@pytest.mark.parametrize("active", [True, False])
def test_read_interests_by_active(
    client: TestClient, session: Session, book: Book, active: bool
) -> None:
    """Every interest in a page filtered by `active` matches it."""
    session.add(
        PriceInterest(
            isbn=book.isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=active
        )
    )
    session.commit()

    response = client.get("/interests/", params={"active": active, "limit": 100})
    assert response.status_code == status.HTTP_200_OK
    items = response.json()["items"]
    assert items
    assert all(interest["active"] is active for interest in items)


def test_update_interest(client: TestClient, session: Session, book: Book) -> None:
    """An interest can be deactivated, then reactivated."""
    interest = PriceInterest(
        isbn=book.isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=True
    )
    session.add(interest)
    session.commit()

    for active in (False, True):
        response = client.patch(f"/interests/{interest.id}", json={"active": active})
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["active"] is active
        session.refresh(interest)
        assert interest.active is active


def test_update_interest_conflict(
    client: TestClient, session: Session, book: Book
) -> None:
    """An interest can't be reactivated while another one is active."""
    old = PriceInterest(
        isbn=book.isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=False
    )
    new = PriceInterest(
        isbn=book.isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=True
    )
    session.add_all([old, new])
    session.commit()

    response = client.patch(f"/interests/{old.id}", json={"active": True})
    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.parametrize(
    ("interest_id", "status_code"),
    [
        (uuid7(), status.HTTP_404_NOT_FOUND),  # No such interest.
        ("not-a-uuid", status.HTTP_422_UNPROCESSABLE_CONTENT),
    ],
)
def test_update_interest_errors(
    client: TestClient, interest_id: UUID | str, status_code: int
) -> None:
    """Unknown interests and malformed IDs are refused."""
    response = client.patch(f"/interests/{interest_id}", json={"active": False})
    assert response.status_code == status_code
