"""Tests for the prestart job, against the dev database."""

import pytest
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory

from app.core.db import engine
from app.jobs.prestart import ALEMBIC_INI, main


# The `session` fixture refuses to run unless the stack is the dev stack.
@pytest.mark.usefixtures("session")
def test_prestart() -> None:
    """Prestart reaches the database and leaves it at the latest revision.

    The dev database is already at the latest revision, so nothing changes.
    Migrating from an empty database is covered by CI, which starts every run
    with a new one.
    """
    main()

    head = ScriptDirectory.from_config(Config(ALEMBIC_INI)).get_current_head()
    with engine.connect() as connection:
        current = MigrationContext.configure(connection).get_current_revision()
    assert current == head
