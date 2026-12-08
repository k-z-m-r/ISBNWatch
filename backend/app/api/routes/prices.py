"""Routes for a book's price history."""

from itertools import groupby
from operator import attrgetter
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy.orm import selectinload
from sqlmodel import col, select

from app.api.deps import SessionDep
from shared.models.books import Book
from shared.models.prices import PriceHistoryPublic, PricePoint, StoreFrontPrices
from shared.models.types import ISBN

# cspell: ignore selectinload

router = APIRouter(prefix="/prices", tags=["prices"])


@router.get("/")
def read_prices(
    isbn: Annotated[ISBN, Query()], session: SessionDep
) -> PriceHistoryPublic:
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
                PricePoint(
                    priceCents=price.priceCents,
                    shippingCents=price.shippingCents,
                    timestamp=price.timestamp,
                )
                for price in store_prices
            ],
        )
        for store_front, store_prices in groupby(prices, key=attrgetter("storeFront"))
    ]

    return PriceHistoryPublic.model_validate(
        book, from_attributes=True, update={"storeFronts": store_fronts}
    )
