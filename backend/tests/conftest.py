"""Shared test fixtures.

Tests may only reach the database through the `session` fixture. It refuses
to run unless the stack is the dev stack, and every change a test makes is
rolled back afterwards.
"""

from collections.abc import Generator

import pytest
from sqlmodel import Session

from app.core.config import settings
from app.core.db import engine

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

    The routes' own `commit()` and `rollback()` calls only release or roll back
    savepoints inside the test's transaction, so nothing is ever saved.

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
