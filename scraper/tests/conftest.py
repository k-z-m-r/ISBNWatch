"""Shared test fixtures.

Tests may only reach the database through the `session` fixture. It refuses
to run unless the stack is the dev stack, and every change a test makes is
rolled back afterwards. Fixtures never delete data a test didn't create.

Tests that use the database or make requests are async, and marked
`@pytest.mark.anyio`.

Email tests send to the dev stack's Mailpit with the `mailpit` settings, put
`marker` in what they send, and read it back with `inbox`. Only the emails with
the test's marker are deleted afterwards.

The fixtures and constants copied from the backend's tests are duplicated on
purpose for now.
"""

import os
from collections.abc import AsyncGenerator
from uuid import uuid4

import httpx2
import pytest
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from scraper.config import Settings, settings
from shared.models import Book
from tests.constants import DUNE_ISBN13

# The dev stack's Mailpit's API, under the path its inbox is served at.
MAILPIT_API = f"http://mailpit:{os.environ.get('MAILPIT_PORT')}/mailpit/api/v1"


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


@pytest.fixture
def mailpit() -> Settings:
    """Copy the settings, sending email to Mailpit without TLS or a login.

    Returns:
        The copy. The shared settings are left unchanged.
    """
    return settings.model_copy(
        update={
            "SMTP_HOST": "mailpit",
            # Mailpit listens on `SMTP_PORT`, or its default without it.
            "SMTP_PORT": settings.SMTP_PORT or 1025,
            "SMTP_SECURITY": "plain",
            "SMTP_USER": None,
            "SMTP_PASSWORD": None,
            "EMAILS_FROM_EMAIL": "alerts@example.com",
            "EMAILS_FROM_NAME": "ISBNWatch",
            "EMAILS_TO_EMAIL": "reader@example.com",
        }
    )


@pytest.fixture
async def inbox() -> AsyncGenerator[httpx2.AsyncClient]:
    """Read Mailpit's inbox, through its API.

    Yields:
        A client for the API.
    """
    async with httpx2.AsyncClient(base_url=MAILPIT_API) as client:
        yield client


@pytest.fixture
async def marker(inbox: httpx2.AsyncClient) -> AsyncGenerator[str]:
    """Make text no other email has, and delete its emails after the test.

    A test puts it in the emails it sends, to find them among the rest.

    Args:
        inbox: The client for Mailpit's API.

    Yields:
        The text.
    """
    marker = f"test-{uuid4().hex}"
    yield marker

    # Only this test's emails, so the rest of the inbox stays. Without IDs,
    # Mailpit deletes every email.
    search = await inbox.get("/search", params={"query": marker})
    ids = [email["ID"] for email in search.json()["messages"]]
    if ids:
        await inbox.request("DELETE", "/messages", json={"IDs": ids})
