"""Routes for a book's price history."""

from itertools import groupby
from operator import attrgetter
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlmodel import col, select

from app.api.deps import SessionDep
from app.models.prices import (
    PriceFilters,
    PriceHistoryPublic,
    PricePoint,
    StoreFrontPrices,
)
from shared.models.books import Book
from shared.models.prices import PriceHistory

router = APIRouter(prefix="/prices", tags=["prices"])


@router.get("/")
def read_prices(
    query: Annotated[PriceFilters, Query()], session: SessionDep
) -> PriceHistoryPublic:
    """Get a book and its price history by its ISBN.

    Without `since` or `until`, every saved price is returned.

    Args:
        query: The book's ISBN, and when its prices were fetched.
        session: The database session.

    Returns:
        The book and its prices, grouped by store front and condition.
    """
    book = session.exec(select(Book).where(Book.isbn == query.isbn)).first()
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )

    # Order by store front and condition, oldest first within each, to group
    # them below.
    # `since` is inclusive and `until` exclusive, so back-to-back ranges don't
    # overlap.
    prices = (
        select(PriceHistory)
        .where(PriceHistory.isbn == book.isbn)
        .order_by(
            col(PriceHistory.storeFront),
            col(PriceHistory.condition),
            col(PriceHistory.timestamp),
        )
    )
    if query.since is not None:
        prices = prices.where(col(PriceHistory.timestamp) >= query.since)
    if query.until is not None:
        prices = prices.where(col(PriceHistory.timestamp) < query.until)

    store_fronts = [
        StoreFrontPrices(
            storeFront=store_front,
            condition=condition,
            prices=[
                PricePoint.model_validate(price, from_attributes=True)
                for price in store_prices
            ],
        )
        for (store_front, condition), store_prices in groupby(
            session.exec(prices), key=attrgetter("storeFront", "condition")
        )
    ]

    return PriceHistoryPublic.model_validate(
        book, from_attributes=True, update={"storeFronts": store_fronts}
    )
