"""Tests for the book routes, using Open Library live."""

from datetime import UTC, datetime
from typing import Any

import httpx2
import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session, col, select

from app.api.deps import get_http_client
from app.main import app
from shared.models import Book, PriceHistory, PriceInterest
from shared.models.types import Condition, StoreFront
from tests.constants import DUNE_ISBN10, DUNE_ISBN13, UNKNOWN_ISBN

HOBBIT = "9780547928227"
# A second ISBN no saved book has, beside `UNKNOWN_ISBN`.
OTHER_ISBN = "9799999999983"
HOBBIT_ISBN10 = "054792822X"


def test_create_and_read_book(client: TestClient, session: Session) -> None:
    """A book added by its ISBN-10 is saved as its ISBN-13, and only once."""
    if session.exec(select(Book).where(Book.isbn == HOBBIT)).first() is not None:
        pytest.fail(f"Remove {HOBBIT} from the dev database to run this test")

    response = client.post("/books/", json={"isbn": HOBBIT_ISBN10})
    assert response.status_code == status.HTTP_201_CREATED
    created = response.json()
    assert created["isbn"] == HOBBIT
    assert created["id"]

    response = client.get(f"/books/{HOBBIT}")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == created

    response = client.post("/books/", json={"isbn": HOBBIT})
    assert response.status_code == status.HTTP_409_CONFLICT


def test_read_book_by_isbn10(client: TestClient, book: Book) -> None:
    """A book can be read by its ISBN-10."""
    response = client.get(f"/books/{DUNE_ISBN10}")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["isbn"] == book.isbn == DUNE_ISBN13


@pytest.mark.parametrize(
    ("method", "url", "body"),
    [
        ("GET", f"/books/{UNKNOWN_ISBN}", None),  # Not saved.
        ("DELETE", f"/books/{UNKNOWN_ISBN}", None),  # Not saved.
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
            httpx2.MockTransport(
                lambda _: httpx2.Response(200, json={"title": "Dune"})
            ),
            status.HTTP_404_NOT_FOUND,
        ),  # The record is incomplete.
        (
            httpx2.MockTransport(lambda _: httpx2.Response(500)),
            status.HTTP_502_BAD_GATEWAY,
        ),  # Open Library is down.
    ],
)
def test_create_book_errors(
    client: TestClient,
    caplog: pytest.LogCaptureFixture,
    transport: httpx2.MockTransport,
    status_code: int,
) -> None:
    """Books Open Library can't provide aren't created, and its failures are logged."""
    app.dependency_overrides[get_http_client] = lambda: httpx2.Client(
        transport=transport
    )
    response = client.post("/books/", json={"isbn": UNKNOWN_ISBN})
    assert response.status_code == status_code
    # Only Open Library failing is logged, not an ISBN it can't provide.
    assert ("Could not fetch" in caplog.text) == (
        status_code == status.HTTP_502_BAD_GATEWAY
    )


def test_read_books(client: TestClient, session: Session) -> None:
    """Books come a page at a time, with the total count."""
    books = select(Book).order_by(col(Book.title), col(Book.isbn))
    expected = [saved.isbn for saved in session.exec(books)]
    sort = ["title", "isbn"]

    # Skip the first book, and get the next two.
    response = client.get("/books/", params={"offset": 1, "limit": 2, "sort": sort})
    assert response.status_code == status.HTTP_200_OK
    page = response.json()
    assert page["count"] == len(expected)
    assert [item["isbn"] for item in page["items"]] == expected[1:3]

    # By default, the first 20.
    response = client.get("/books/", params={"sort": sort})
    assert [item["isbn"] for item in response.json()["items"]] == expected[:20]


@pytest.mark.parametrize(
    ("sort", "order"),
    [
        (["title"], [col(Book.title)]),
        (["-title"], [col(Book.title).desc()]),
        (["author", "-title"], [col(Book.author), col(Book.title).desc()]),
    ],
)
@pytest.mark.usefixtures("book")
def test_read_books_sorted(
    client: TestClient, session: Session, sort: list[str], order: list[Any]
) -> None:
    """Books are sorted by each column in turn, `-` sorting it descending."""
    # Compare the sorted columns only, which ties leave in any order.
    columns = [name.removeprefix("-") for name in sort]
    books = select(Book).order_by(*order).limit(100)
    expected = [
        [getattr(saved, name) for name in columns] for saved in session.exec(books)
    ]

    response = client.get("/books/", params={"sort": sort, "limit": 100})
    assert response.status_code == status.HTTP_200_OK
    items = response.json()["items"]
    assert [[item[name] for name in columns] for item in items] == expected


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({"title": "zzqx alpha"}, [UNKNOWN_ISBN]),  # Ignoring case.
        ({"author": "JJKW"}, [OTHER_ISBN]),
        ({"title": "Zzqx"}, []),  # Without `*`, the whole title.
        ({"title": "Zzqx*"}, [OTHER_ISBN, UNKNOWN_ISBN]),
        ({"title": "zzqx*beta"}, [OTHER_ISBN]),  # `*` matches anything between.
        ({"isbn": f"*{OTHER_ISBN[-6:]}"}, [OTHER_ISBN]),
        ({"isbn": "979-9999-99998-3"}, [OTHER_ISBN]),  # Ignoring hyphens.
        ({"title": "Zzqx*", "author": "Qqvw"}, [UNKNOWN_ISBN]),  # Both.
    ],
)
def test_read_books_filtered(
    client: TestClient,
    session: Session,
    params: dict[str, str],
    expected: list[str],
) -> None:
    """Books are filtered by each field given, and only by those."""
    # Titles and authors no other book has.
    session.add_all(
        [
            Book(isbn=UNKNOWN_ISBN, title="Zzqx Alpha", author="Qqvw", imageUrl=None),
            Book(isbn=OTHER_ISBN, title="Zzqx Beta", author="Jjkw", imageUrl=None),
        ]
    )
    session.commit()

    response = client.get("/books/", params={**params, "sort": "isbn"})
    assert response.status_code == status.HTTP_200_OK
    page = response.json()
    assert [item["isbn"] for item in page["items"]] == expected
    assert page["count"] == len(expected)


def test_read_books_unknown_sort(client: TestClient) -> None:
    """Sorting by anything but the table's columns is rejected, naming it."""
    response = client.get("/books/", params={"sort": ["title", "-price"]})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert response.json() == {"detail": "Can't sort by -price"}


@pytest.mark.parametrize("params", [{"offset": -1}, {"limit": 0}, {"limit": 101}])
def test_read_books_invalid_page(client: TestClient, params: dict[str, int]) -> None:
    """A negative offset, or a limit outside 1 to 100, is rejected."""
    response = client.get("/books/", params=params)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_delete_book(client: TestClient, session: Session, book: Book) -> None:
    """Deleting a book deletes its interests and prices too."""
    # Inactive, so it can't clash with an active interest already saved.
    interest = PriceInterest(
        isbn=book.isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=False
    )
    price = PriceHistory(
        isbn=book.isbn,
        storeFront=StoreFront.BARNES_AND_NOBLE,
        condition=Condition.NEW,
        priceCents=1099,
        shippingCents=0,
        listingUrl="https://www.barnesandnoble.com/1099",
        timestamp=datetime.now(UTC),
    )
    session.add_all([interest, price])
    session.commit()

    response = client.delete(f"/books/{book.isbn}")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"message": "Book deleted"}

    # Query the database, not the session's copies of the deleted rows.
    assert session.exec(select(Book).where(Book.id == book.id)).first() is None
    interests = select(PriceInterest).where(PriceInterest.id == interest.id)
    assert session.exec(interests).first() is None
    prices = select(PriceHistory).where(PriceHistory.id == price.id)
    assert session.exec(prices).first() is None
