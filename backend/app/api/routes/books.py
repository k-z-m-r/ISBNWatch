"""Routes for books."""

from fastapi import APIRouter, HTTPException, status

from app.api.models.books import Book, BookCreate, BookPublic
from app.api.models.types import ISBN
from app.core.deps import SessionDep

router = APIRouter(prefix="/books", tags=["books"])


def _fetch_metadata(isbn: ISBN) -> BookPublic:
    """Look up a book's metadata by its ISBN.

    Args:
        isbn: The book's ISBN.

    Returns:
        The book's metadata.
    """
    # ==========================================================================
    # TODO: Fetch the real metadata.
    #
    #
    #
    #
    #
    #
    #
    #
    #
    #
    # ==========================================================================
    return BookPublic(
        isbn=isbn,
        title="Placeholder Title",
        author="Placeholder Author",
        description=None,
        imageUrl=None,
    )


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_book(book_in: BookCreate, session: SessionDep) -> BookPublic:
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
    book = Book.model_validate(_fetch_metadata(book_in.isbn))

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
