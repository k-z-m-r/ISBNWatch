"""Routes for books, their prices and price interests."""

from itertools import groupby
from operator import attrgetter

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from sqlmodel import col, select

from app.core.deps import SessionDep
from app.models.books import Book, BookCreate, BookPublic
from app.models.interests import (
    PriceInterest,
    PriceInterestCreate,
    PriceInterestPublic,
)
from app.models.prices import PriceHistoryPublic, PricePoint, StoreFrontPrices
from app.models.types import ISBN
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


@router.get("/{isbn}/prices")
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


@router.post("/{isbn}/interests", status_code=status.HTTP_201_CREATED)
def create_interests(
    isbn: ISBN, interests_in: PriceInterestCreate, session: SessionDep
) -> list[PriceInterestPublic]:
    """Start tracking a book's price at the given store fronts.

    Args:
        isbn: The book's ISBN.
        interests_in: The store fronts to track the price at.
        session: The database session.

    Returns:
        The book's active interests at the requested store fronts.
    """
    # Interests can only be added to a saved book.
    if session.get(Book, isbn) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )

    # Drop repeated store fronts, keeping the request's order.
    store_fronts = list(dict.fromkeys(interests_in.storeFronts))

    # Find the store fronts that already have an interest, active or not.
    interests = {
        interest.storeFront: interest
        for interest in session.exec(
            select(PriceInterest).where(
                PriceInterest.isbn == isbn,
                col(PriceInterest.storeFront).in_(store_fronts),
            )
        )
    }

    # Turn inactive interests back on, and add one for each missing store front.
    for store_front in store_fronts:
        if store_front in interests:
            interests[store_front].active = True
        else:
            interests[store_front] = PriceInterest(
                isbn=isbn, storeFront=store_front, active=True
            )
        session.add(interests[store_front])

    # Save the new interests, unless another request saved the same ones first.
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Interest already exists"
        ) from error

    return [
        PriceInterestPublic.model_validate(interest, from_attributes=True)
        for interest in interests.values()
    ]
