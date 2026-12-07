"""Routes for interests in tracking a book's price."""

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import col, select

from app.api.deps import SessionDep, SettingsDep
from app.models.books import Book
from app.models.interests import (
    PriceInterest,
    PriceInterestCreate,
    PriceInterestPublic,
)
from app.services.scrapers.errors import ScraperNotConfiguredError
from app.services.scrapers.registry import get_scraper

router = APIRouter(prefix="/interests", tags=["interests"])


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_interests(
    interests_in: PriceInterestCreate, session: SessionDep, settings: SettingsDep
) -> list[PriceInterestPublic]:
    """Start tracking a book's price at the given store fronts.

    Args:
        interests_in: The book's ISBN and the store fronts to track.
        session: The database session.
        settings: The application settings.

    Returns:
        The book's active interests at the requested store fronts.
    """
    # Interests can only be added to a saved book.
    isbn = interests_in.isbn
    if await session.get(Book, isbn) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )

    # Drop repeated store fronts, keeping the request's order.
    store_fronts = list(dict.fromkeys(interests_in.storeFronts))

    # Only store fronts whose scraper is configured can be tracked.
    for store_front in store_fronts:
        try:
            get_scraper(store_front, settings)
        except ScraperNotConfiguredError as error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{store_front} is not configured",
            ) from error

    # Find the store fronts that already have an interest, active or not.
    interests = {
        interest.storeFront: interest
        for interest in await session.exec(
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
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Interest already exists"
        ) from error

    return [
        PriceInterestPublic.model_validate(interest, from_attributes=True)
        for interest in interests.values()
    ]
