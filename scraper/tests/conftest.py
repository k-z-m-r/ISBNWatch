"""Shared test fixtures.

Tests may only reach the database through the `session` fixture. It refuses
to run unless the stack is the dev stack, and every change a test makes is
rolled back afterwards. Fixtures never delete data a test didn't create.

Tests that use the database or make requests are async, and marked
`@pytest.mark.anyio`.

The fixtures and constants copied from the backend's tests are duplicated on
purpose for now.
"""

from collections.abc import AsyncGenerator

import pytest
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from scraper.config import Settings, settings
from shared.models import Book
from tests.constants import DUNE_ISBN13


def validate_test_db() -> None:
    """Refuse to run unless the stack is the dev stack."""
    if settings.ENVIRONMENT != "dev":
        raise RuntimeError(
            f"Tests only run on the dev stack, not {settings.ENVIRONMENT!r}"
        )


@pytest.fixture
async def session() -> AsyncGenerator[AsyncSession]:
    """Open a database session whose changes are rolled back after the test.

    The job's own `commit()` calls only release savepoints inside the test's
    transaction, so nothing is ever saved.

    Each test gets its own engine without a connection pool, since a
    connection can't be reused across the event loops of different tests.

    Yields:
        The session.
    """
    validate_test_db()
    engine = create_async_engine(settings.POSTGRES_URI, poolclass=NullPool)
    async with engine.connect() as connection:
        transaction = await connection.begin()
        async with AsyncSession(
            bind=connection,
            join_transaction_mode="create_savepoint",
            expire_on_commit=False,
        ) as test_session:
            yield test_session
        await transaction.rollback()
    await engine.dispose()


@pytest.fixture(scope="session")
def unconfigured() -> Settings:
    """Copy the settings, leaving every optional store unconfigured.

    Returns:
        The copy. The shared settings are left unchanged.
    """
    return settings.model_copy(
        update={"EBAY_CLIENT_ID": None, "EBAY_CLIENT_SECRET": None}
    )


@pytest.fixture
async def book(session: AsyncSession) -> Book:
    """Get Dune, saving it first if the database doesn't have it yet.

    Args:
        session: The test's database session.

    Returns:
        The saved book.
    """
    books = await session.exec(select(Book).where(Book.isbn == DUNE_ISBN13))
    if (existing := books.first()) is not None:
        return existing
    book = Book(isbn=DUNE_ISBN13, title="Dune", author="Frank Herbert", imageUrl=None)
    session.add(book)
    await session.commit()
    return book
