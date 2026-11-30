"""Book metadata from Open Library."""

from typing import NamedTuple

import httpx
from fastapi import HTTPException, status

from app.api.models.types import ISBN

_OPEN_LIBRARY_URL = "https://openlibrary.org"
_COVERS_URL = "https://covers.openlibrary.org/b/id"
_TIMEOUT_SECONDS = 10


class BookMetadata(NamedTuple):
    """A book's metadata, with the same fields as `BookPublic`."""

    isbn: str
    title: str
    author: str
    description: str | None
    imageUrl: str | None


def fetch_metadata(isbn: ISBN) -> BookMetadata:
    """Look up a book's metadata on Open Library by its ISBN.

    Args:
        isbn: The book's ISBN.

    Returns:
        The book's metadata.
    """
    try:
        with httpx.Client(
            base_url=_OPEN_LIBRARY_URL,
            timeout=_TIMEOUT_SECONDS,
            # `/isbn/{isbn}.json` redirects to the edition's `/books/...` URL.
            follow_redirects=True,
        ) as client:
            # Get the edition with this ISBN.
            response = client.get(f"/isbn/{isbn}.json")
            if response.status_code == status.HTTP_404_NOT_FOUND:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="ISBN not found on Open Library",
                )
            response.raise_for_status()
            edition = response.json()

            # Get the name of the edition's first author.
            author_key = edition["authors"][0]["key"]
            response = client.get(f"{author_key}.json")
            response.raise_for_status()
            author = response.json()
    except httpx.HTTPError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not reach Open Library",
        ) from error

    # The description is either a string or a `{"type", "value"}` object.
    description = edition.get("description")
    if isinstance(description, dict):
        description = description.get("value")

    # Use the edition's first cover, if it has one.
    covers = edition.get("covers") or []
    image_url = f"{_COVERS_URL}/{covers[0]}-L.jpg" if covers else None

    return BookMetadata(
        isbn=isbn,
        title=edition["title"],
        author=author["name"],
        description=description,
        imageUrl=image_url,
    )
