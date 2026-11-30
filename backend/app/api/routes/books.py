"""Routes for books."""

from fastapi import APIRouter, HTTPException, status

from app.api.models.books import Book, BookPublic
from app.api.models.types import ISBN
from app.core.deps import SessionDep

router = APIRouter(prefix="/books", tags=["books"])


@router.get("/{isbn}")
def read_book(isbn: ISBN, session: SessionDep) -> BookPublic:
    """Get a book by its ISBN.

    Args:
        isbn: The book's ISBN.
        session: The database session.

    Returns:
        The book.
    """
    book = session.get(Book, isbn)
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )
    return BookPublic.model_validate(book)
