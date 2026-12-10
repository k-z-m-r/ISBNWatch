"""Tests for the prestart job, against the dev database."""

import pytest
from sqlalchemy import inspect
from sqlmodel import SQLModel

from app.core.db import engine
from app.jobs.prestart import main


# The `session` fixture refuses to run unless the stack is the dev stack.
@pytest.mark.usefixtures("session")
def test_prestart() -> None:
    """Prestart reaches the database, and every table exists afterwards.

    The dev database already has its tables, so nothing changes. Building them
    from an empty database is covered by CI, which starts every run with a new
    one.
    """
    main()

    tables = inspect(engine).get_table_names()
    assert set(SQLModel.metadata.tables) <= set(tables)
