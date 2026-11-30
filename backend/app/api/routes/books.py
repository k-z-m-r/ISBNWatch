"""Routes for books and their prices."""

from itertools import groupby
from operator import attrgetter

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from sqlmodel import col, select

from app.api.models.books import (
    Book,
    BookCreate,
    BookPublic,
    PriceHistoryPublic,
    PricePoint,
    StoreFrontPrices,
)
from app.api.models.types import ISBN
from app.core.deps import SessionDep
from app.services.openlibrary import fetch_metadata

# cspell: ignore openlibrary, selectinload

router = APIRouter(prefix="/books", tags=["books"])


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
    book = Book.model_validate(fetch_metadata(book_in.isbn), from_attributes=True)

    # Save the book, unless another request saved the same ISBN first.
    session.add(book)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Book already exists"
        ) from error

    return book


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

    return book


@router.get("/prices/{isbn}")
def read_prices(isbn: ISBN, session: SessionDep) -> PriceHistoryPublic:
    """Get a book and its price history by its ISBN.

    Args:
        isbn: The book's ISBN.
        session: The database session.

    Returns:
        The book and its prices, grouped by store front.
    """
    # Load the book and its prices together.
    load_prices = selectinload(col(Book.prices))  # ty: ignore[invalid-argument-type]
    book = session.exec(
        select(Book).where(Book.isbn == isbn).options(load_prices)
    ).first()
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )

    # Group the prices by store front, oldest first within each.
    prices = sorted(book.prices, key=attrgetter("storeFront", "timestamp"))
    store_fronts = [
        StoreFrontPrices(
            storeFront=store_front,
            prices=[
                PricePoint(priceCents=price.priceCents, timestamp=price.timestamp)
                for price in store_prices
            ],
        )
        for store_front, store_prices in groupby(prices, key=attrgetter("storeFront"))
    ]

    return PriceHistoryPublic.model_validate(
        book, from_attributes=True, update={"storeFronts": store_fronts}
    )
