"""Prepare the database before the backend starts.

Waits for the database to accept connections, then migrates it to the latest
revision with Alembic.
"""

import logging
from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory

from app.core.db import engine, wait_for_db

# `backend/alembic.ini`, found from this file so prestart works from any directory.
_ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


def main() -> None:
    """Wait for the database, then migrate it if it isn't at the latest revision."""
    logging.basicConfig(level=logging.INFO)
    wait_for_db(engine)

    config = Config(_ALEMBIC_INI)

    # Compare the newest revision in `app/alembic/versions/` with the one the
    # database records in `alembic_version`. A new database has none.
    head = ScriptDirectory.from_config(config).get_current_head()
    with engine.connect() as connection:
        current = MigrationContext.configure(connection).get_current_revision()
    # Apply every revision between the two, in order.
    if current != head:
        command.upgrade(config, "head")


if __name__ == "__main__":
    main()
