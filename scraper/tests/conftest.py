"""Shared test fixtures.

Tests may only reach the database through the `session` fixture. It refuses
to run unless the stack is the dev stack, and every change a test makes is
rolled back afterwards. Fixtures never delete data a test didn't create.

The fixtures and constants copied from the backend's tests are duplicated on
purpose for now.
"""

from collections.abc import Generator

import pytest
from sqlmodel import Session

from scraper.config import Settings, settings
from scraper.db import engine
from shared.models import Book
from tests.constants import DUNE_ISBN

# cspell: ignore savepoint, savepoints


def validate_test_db() -> None:
    """Refuse to run unless the stack is the dev stack."""
    if settings.ENVIRONMENT != "dev":
        raise RuntimeError(
            f"Tests only run on the dev stack, not {settings.ENVIRONMENT!r}"
        )


@pytest.fixture
def session() -> Generator[Session]:
    """Open a database session whose changes are rolled back after the test.

    The job's own `commit()` calls only release savepoints inside the test's
    transaction, so nothing is ever saved.

    Yields:
        The session.
    """
    validate_test_db()
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(
            bind=connection,
            join_transaction_mode="create_savepoint",
            expire_on_commit=False,
        ) as test_session:
            yield test_session
        transaction.rollback()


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
def book(session: Session) -> Book:
    """Get Dune, saving it first if the database doesn't have it yet.

    Args:
        session: The test's database session.

    Returns:
        The saved book.
    """
    if (existing := session.get(Book, DUNE_ISBN)) is not None:
        return existing
    book = Book(isbn=DUNE_ISBN, title="Dune", author="Frank Herbert", imageUrl=None)
    session.add(book)
    session.commit()
    return book
