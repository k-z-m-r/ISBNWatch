"""Routes for interests in tracking a book's price."""

import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import col, select

from app.api.deps import SessionDep
from app.models.interests import (
    PriceInterestCreate,
    PriceInterestFilters,
    PriceInterestPublic,
    PriceInterestUpdate,
)
from app.models.pagination import Paginated
from shared.models.books import Book
from shared.models.interests import PriceInterest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/interests", tags=["interests"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_interests(
    interests_in: PriceInterestCreate, session: SessionDep
) -> list[PriceInterestPublic]:
    """Start tracking a book's price at the given store fronts.

    Args:
        interests_in: The book's ISBN and the store fronts to track.
        session: The database session.

    Returns:
        The book's active interests at the requested store fronts.
    """
    # Interests can only be added to a saved book.
    isbn = interests_in.isbn
    if session.exec(select(Book).where(Book.isbn == isbn)).first() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )

    # Drop repeated store fronts, keeping the request's order.
    store_fronts = list(dict.fromkeys(interests_in.storeFronts))

    # Find the store fronts that already have an active interest.
    interests = {
        interest.storeFront: interest
        for interest in session.exec(
            select(PriceInterest).where(
                PriceInterest.isbn == isbn,
                col(PriceInterest.storeFront).in_(store_fronts),
                col(PriceInterest.active),
            )
        )
    }

    # Add an active interest for each store front that has none.
    new = [store_front for store_front in store_fronts if store_front not in interests]
    for store_front in new:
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

    for store_front in new:
        logger.info("Tracking %s at %s", isbn, store_front)
    return [
        PriceInterestPublic.model_validate(interest, from_attributes=True)
        for interest in interests.values()
    ]


@router.get("/")
def read_interests(
    query: Annotated[PriceInterestFilters, Query()], session: SessionDep
) -> Paginated[PriceInterestPublic]:
    """Get a page of the interests, ordered by ISBN, then store front.

    Args:
        query: Which interests to get, and the page of them.
        session: The database session.

    Returns:
        The page of interests.
    """
    # A book can have several interests at a store front, so order by ID too.
    interests = select(PriceInterest).order_by(
        col(PriceInterest.isbn), col(PriceInterest.storeFront), col(PriceInterest.id)
    )
    if query.isbn is not None:
        interests = interests.where(PriceInterest.isbn == query.isbn)
    if query.active is not None:
        interests = interests.where(PriceInterest.active == query.active)
    return Paginated[PriceInterestPublic].fetch(session, interests, query)


@router.patch("/{interest_id}")
def update_interest(
    interest_id: UUID, interest_in: PriceInterestUpdate, session: SessionDep
) -> PriceInterestPublic:
    """Start or stop tracking an interest's price.

    Args:
        interest_id: The interest's ID.
        interest_in: Whether to track the price.
        session: The database session.

    Returns:
        The updated interest.
    """
    interest = session.get(PriceInterest, interest_id)
    if interest is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Interest not found"
        )

    # Save the change, unless the book already has another active interest at
    # the store front.
    interest.active = interest_in.active
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The book already has an active interest at this store front",
        ) from error

    if interest.active:
        logger.info("Tracking %s at %s again", interest.isbn, interest.storeFront)
    else:
        logger.info("Stopped tracking %s at %s", interest.isbn, interest.storeFront)
    return PriceInterestPublic.model_validate(interest, from_attributes=True)
