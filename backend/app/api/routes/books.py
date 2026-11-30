"""Routes for books."""

import httpx
from fastapi import APIRouter, HTTPException, status

from app.api.models.books import Book, BookCreate, BookPublic
from app.api.models.types import ISBN
from app.core.deps import SessionDep

router = APIRouter(prefix="/books", tags=["books"])


_OPEN_LIBRARY_URL = "https://openlibrary.org"
_COVERS_URL = "https://covers.openlibrary.org/b/id"
_TIMEOUT_SECONDS = 10


async def _fetch_metadata(isbn: ISBN) -> BookPublic:
    """Look up a book's metadata on Open Library by its ISBN.

    Args:
        isbn: The book's ISBN.

    Returns:
        The book's metadata.
    """
    async with httpx.AsyncClient(
        base_url=_OPEN_LIBRARY_URL,
        timeout=_TIMEOUT_SECONDS,
        # `/isbn/{isbn}.json` redirects to the edition's `/books/...` URL.
        follow_redirects=True,
    ) as client:
        # Get the edition with this ISBN.
        response = await client.get(f"/isbn/{isbn}.json")
        if response.status_code == status.HTTP_404_NOT_FOUND:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ISBN not found on Open Library",
            )
        response.raise_for_status()
        edition = response.json()

        # Get the name of the edition's first author.
        author_key = edition["authors"][0]["key"]
        response = await client.get(f"{author_key}.json")
        response.raise_for_status()
        author = response.json()

    # The description is either a string or a `{"type", "value"}` object.
    description = edition.get("description")
    if isinstance(description, dict):
        description = description.get("value")

    # Use the edition's first cover, if it has one.
    covers = edition.get("covers") or []
    image_url = f"{_COVERS_URL}/{covers[0]}-L.jpg" if covers else None

    return BookPublic(
        isbn=isbn,
        title=edition["title"],
        author=author["name"],
        description=description,
        imageUrl=image_url,
    )


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_book(book_in: BookCreate, session: SessionDep) -> BookPublic:
    """Add a book by its ISBN.

    Args:
        book_in: The book's ISBN.
        session: The database session.

    Returns:
        The new book.
    """
    # Each ISBN can only be added once.
    if session.get(Book, book_in.isbn) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Book already exists"
        )

    # Fill in the title, author, etc. from the ISBN.
    book = Book.model_validate(await _fetch_metadata(book_in.isbn))

    # Save the book and reload it as stored.
    session.add(book)
    session.commit()
    session.refresh(book)

    return BookPublic.model_validate(book)


@router.get("/{isbn}")
def read_book(isbn: ISBN, session: SessionDep) -> BookPublic:
    """Get a book by its ISBN.

    Args:
        isbn: The book's ISBN.
        session: The database session.

    Returns:
        The book.
    """
    # Look up the book by its primary key.
    book = session.get(Book, isbn)
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )

    return BookPublic.model_validate(book)
