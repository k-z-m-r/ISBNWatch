"""Tests for the book routes, using Open Library live."""

import httpx
import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.api.deps import get_http_client
from app.main import app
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


@pytest.mark.parametrize(
    ("method", "url", "body"),
    [
        ("GET", f"/books/{UNKNOWN_ISBN}", None),  # Not saved.
        ("POST", "/books/", {"isbn": UNKNOWN_ISBN}),  # Live: not on Open Library.
    ],
)
def test_unknown_book(
    client: TestClient, method: str, url: str, body: dict[str, str] | None
) -> None:
    """A book that isn't saved or on Open Library is not found."""
    response = client.request(method, url, json=body)
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.parametrize(
    ("transport", "status_code"),
    [
        (
            httpx.MockTransport(lambda _: httpx.Response(200, json={"title": "Dune"})),
            status.HTTP_404_NOT_FOUND,
        ),  # The record is incomplete.
        (
            httpx.MockTransport(lambda _: httpx.Response(500)),
            status.HTTP_502_BAD_GATEWAY,
        ),  # Open Library is down.
    ],
)
def test_create_book_errors(
    client: TestClient, transport: httpx.MockTransport, status_code: int
) -> None:
    """Books Open Library can't provide aren't created."""
    app.dependency_overrides[get_http_client] = lambda: httpx.Client(
        transport=transport
    )
    response = client.post("/books/", json={"isbn": UNKNOWN_ISBN})
    assert response.status_code == status_code
