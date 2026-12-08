"""Tests for the price interest routes."""

from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from shared.models import Book
from shared.models.interests import PriceInterest
from shared.models.types import StoreFront
from tests.constants import UNKNOWN_ISBN


def test_create_interests(client: TestClient, session: Session, book: Book) -> None:
    """Repeated store fronts are collapsed, and inactive interests reactivated."""
    request = {
        "isbn": book.isbn,
        "storeFronts": [StoreFront.BARNES_AND_NOBLE] * 2,
    }
    response = client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_201_CREATED
    (interest,) = response.json()
    assert interest["storeFront"] == StoreFront.BARNES_AND_NOBLE
    assert interest["active"]

    saved = session.get(PriceInterest, (book.isbn, StoreFront.BARNES_AND_NOBLE))
    assert saved is not None
    saved.active = False
    session.commit()

    response = client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_201_CREATED
    (interest,) = response.json()
    assert interest["active"]


def test_unknown_book(client: TestClient) -> None:
    """Interests can't be added for a book that isn't saved."""
    request = {
        "isbn": UNKNOWN_ISBN,
        "storeFronts": [StoreFront.BARNES_AND_NOBLE],
    }
    response = client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_404_NOT_FOUND
