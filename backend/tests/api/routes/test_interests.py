"""Tests for the price interest routes."""

import httpx
import pytest
from fastapi import status
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.deps import get_settings
from app.core.config import Settings
from app.main import app
from app.models import Book
from app.models.interests import PriceInterest
from app.models.types import StoreFront
from tests.constants import UNKNOWN_ISBN


@pytest.mark.anyio
async def test_create_interests(
    client: httpx.AsyncClient, session: AsyncSession, book: Book
) -> None:
    """Repeated store fronts are collapsed, and inactive interests reactivated."""
    request = {
        "isbn": book.isbn,
        "storeFronts": [StoreFront.BARNES_AND_NOBLE] * 2,
    }
    response = await client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_201_CREATED
    (interest,) = response.json()
    assert interest["storeFront"] == StoreFront.BARNES_AND_NOBLE
    assert interest["active"]

    saved = await session.get(PriceInterest, (book.isbn, StoreFront.BARNES_AND_NOBLE))
    assert saved is not None
    saved.active = False
    await session.commit()

    response = await client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_201_CREATED
    (interest,) = response.json()
    assert interest["active"]


@pytest.mark.anyio
async def test_unknown_book(client: httpx.AsyncClient) -> None:
    """Interests can't be added for a book that isn't saved."""
    request = {
        "isbn": UNKNOWN_ISBN,
        "storeFronts": [StoreFront.BARNES_AND_NOBLE],
    }
    response = await client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.anyio
async def test_unconfigured_store_front(
    client: httpx.AsyncClient,
    session: AsyncSession,
    book: Book,
    unconfigured: Settings,
) -> None:
    """Interests can't be added at a store front that isn't configured."""
    app.dependency_overrides[get_settings] = lambda: unconfigured
    query = select(PriceInterest).where(PriceInterest.isbn == book.isbn)
    before = (await session.exec(query)).all()

    request = {
        "isbn": book.isbn,
        "storeFronts": [StoreFront.BARNES_AND_NOBLE, StoreFront.EBAY],
    }
    response = await client.post("/interests/", json=request)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

    # Not even the configured store front's interest is saved.
    assert (await session.exec(query)).all() == before
