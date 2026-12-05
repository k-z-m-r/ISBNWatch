"""Tests for the book routes, using Open Library live."""

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.models import Book
from tests.constants import UNKNOWN_ISBN

HOBBIT = "9780547928227"


def test_create_and_read_book(client: TestClient, session: Session) -> None:
    """A book is created from Open Library, read back, and can't be added twice."""
    if session.get(Book, HOBBIT) is not None:
        pytest.fail(f"Remove {HOBBIT} from the dev database to run this test")

    response = client.post("/books/", json={"isbn": HOBBIT})
    assert response.status_code == status.HTTP_201_CREATED
    created = response.json()
    assert created["isbn"] == HOBBIT
    assert created["title"]
    assert created["author"]

    response = client.get(f"/books/{HOBBIT}")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == created

    response = client.post("/books/", json={"isbn": HOBBIT})
    assert response.status_code == status.HTTP_409_CONFLICT


def test_unknown_book(client: TestClient) -> None:
    """An ISBN that isn't saved or on Open Library is not found."""
    response = client.get(f"/books/{UNKNOWN_ISBN}")
    assert response.status_code == status.HTTP_404_NOT_FOUND

    response = client.post("/books/", json={"isbn": UNKNOWN_ISBN})
    assert response.status_code == status.HTTP_404_NOT_FOUND
