"""Book metadata from Open Library."""

import json
from typing import NamedTuple

import httpx

from app.models.types import ISBN
from app.services.openlibrary.errors import (
    IncompleteRecordError,
    OpenLibraryUnreachableError,
    RecordNotFoundError,
)

_OPEN_LIBRARY_URL = "https://openlibrary.org"
_COVERS_URL = "https://covers.openlibrary.org/b/id"


class BookMetadata(NamedTuple):
    """A book's metadata, with the same fields as `BookPublic`."""

    isbn: str
    title: str
    author: str
    imageUrl: str | None


async def fetch_metadata(isbn: ISBN, client: httpx.AsyncClient) -> BookMetadata:
    """Look up a book's metadata on Open Library by its ISBN.

    Args:
        isbn: The book's ISBN.
        client: The HTTP client to make requests with.

    Returns:
        The book's metadata.
    """
    try:
        # Get the edition with this ISBN.
        # `/isbn/{isbn}.json` redirects to the edition's `/books/...` URL.
        response = await client.get(
            f"{_OPEN_LIBRARY_URL}/isbn/{isbn}.json", follow_redirects=True
        )
        if response.status_code == httpx.codes.NOT_FOUND:
            raise RecordNotFoundError(isbn)
        response.raise_for_status()
        edition = response.json()

        # Get the edition's work, which lists the authors more reliably.
        work_key = edition["works"][0]["key"]
        response = await client.get(
            f"{_OPEN_LIBRARY_URL}{work_key}.json", follow_redirects=True
        )
        response.raise_for_status()
        work = response.json()

        # Get the name of the work's first author.
        author_key = work["authors"][0]["author"]["key"]
        response = await client.get(
            f"{_OPEN_LIBRARY_URL}{author_key}.json", follow_redirects=True
        )
        response.raise_for_status()
        author = response.json()

        title = edition["title"]
        author_name = author["name"]
        covers = edition.get("covers") or []
    except (httpx.HTTPError, json.JSONDecodeError) as error:
        raise OpenLibraryUnreachableError(isbn) from error
    except (AttributeError, IndexError, KeyError, TypeError) as error:
        raise IncompleteRecordError(isbn) from error

    # Use the edition's first cover, if it has one.
    image_url = f"{_COVERS_URL}/{covers[0]}-L.jpg" if covers else None

    return BookMetadata(isbn=isbn, title=title, author=author_name, imageUrl=image_url)
