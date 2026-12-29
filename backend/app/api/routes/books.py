"""Routes for books."""

import logging
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Field, SQLModel, col, select

from app.api.deps import HTTPClientDep, SessionDep
from app.models.books import BookCreate, BookFilters, BookPublic
from app.models.pagination import Paginated
from app.services.openlibrary.errors import (
    IncompleteRecordError,
    OpenLibraryError,
    RecordNotFoundError,
)
from app.services.openlibrary.metadata import fetch_metadata
from shared.models.books import Book
from shared.models.types import ISBN

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/books", tags=["books"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_book(
    book_in: BookCreate, session: SessionDep, http_client: HTTPClientDep
) -> BookPublic:
    """Add a book by its ISBN.

    Args:
        book_in: The book's ISBN.
        session: The database session.
        http_client: The HTTP client to reach Open Library with.

    Returns:
        The new book.
    """
    # Each ISBN can only be added once.
    existing = session.exec(select(Book).where(Book.isbn == book_in.isbn)).first()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Book already exists"
        )

    # Fill in the title, author, etc. from the ISBN.
    try:
        metadata = fetch_metadata(book_in.isbn, http_client)
    except RecordNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ISBN not found on Open Library",
        ) from error
    except IncompleteRecordError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Open Library's record for this ISBN is incomplete",
        ) from error
    except OpenLibraryError as error:
        logger.warning(
            "Could not fetch %s from Open Library", book_in.isbn, exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not reach Open Library",
        ) from error
    book = Book.model_validate(metadata, from_attributes=True)

    # Save the book, unless another request saved the same ISBN first.
    session.add(book)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Book already exists"
        ) from error

    logger.info('Added %s, "%s"', book.isbn, book.title)
    return BookPublic.model_validate(book, from_attributes=True)


@router.get("/")
def read_books(
    query: Annotated[BookFilters, Query()], session: SessionDep
) -> Paginated[BookPublic]:
    """Get a page of the saved books, filtered and sorted by the given columns.

    Args:
        query: Which books to get, and the page of them.
        session: The database session.

    Returns:
        The page of books.
    """
    books = select(Book)
    for column, value in [
        (Book.title, query.title),
        (Book.author, query.author),
        (Book.isbn, query.isbn),
    ]:
        if value is not None:
            # `*` is LIKE's `%`. No escape character, so a `\` is just a `\`.
            pattern = f"%{value.replace('*', '%')}%"
            books = books.where(col(column).ilike(pattern, escape=""))
    return Paginated[BookPublic].fetch(session, books, query)


@router.get("/{isbn}")
def read_book(isbn: ISBN, session: SessionDep) -> BookPublic:
    """Get a book by its ISBN.

    Args:
        isbn: The book's ISBN.
        session: The database session.

    Returns:
        The book.
    """
    book = session.exec(select(Book).where(Book.isbn == isbn)).first()
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )

    return BookPublic.model_validate(book, from_attributes=True)


class Message(SQLModel):
    """A message saying what a request did."""

    message: str = Field(
        title="Message",
        description="What the request did.",
    )


@router.delete("/{isbn}")
def delete_book(isbn: ISBN, session: SessionDep) -> Message:
    """Delete a book by its ISBN, with its interests and prices.

    The database deletes the book's interests and prices with it, since their
    foreign keys cascade.

    Args:
        isbn: The book's ISBN.
        session: The database session.

    Returns:
        A message saying the book was deleted.
    """
    book = session.exec(select(Book).where(Book.isbn == isbn)).first()
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )

    session.delete(book)
    session.commit()
    logger.info("Deleted %s", isbn)
    return Message(message="Book deleted")
