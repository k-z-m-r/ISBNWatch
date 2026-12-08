"""Tests for the price interest routes."""

from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.api.deps import get_settings
from app.core.config import Settings
from app.main import app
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


def test_unconfigured_store_front(
    client: TestClient, session: Session, book: Book, unconfigured: Settings
) -> None:
    """Interests can't be added at a store front that isn't configured."""
    app.dependency_overrides[get_settings] = lambda: unconfigured
    query = select(PriceInterest).where(PriceInterest.isbn == book.isbn)
    before = session.exec(query).all()

    request = {
        "isbn": book.isbn,
        "storeFronts": [StoreFront.BARNES_AND_NOBLE, StoreFront.EBAY],
    }
    response = client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

    # Not even the configured store front's interest is saved.
    assert session.exec(query).all() == before
