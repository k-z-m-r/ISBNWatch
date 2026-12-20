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

from app.core.config import settings
from app.core.db import engine, wait_for_db
from shared.logging import configure_logging

logger = logging.getLogger(__name__)

# `backend/alembic.ini`, found from this file so prestart works from any directory.
ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


def main() -> None:
    """Wait for the database, then migrate it if it isn't at the latest revision."""
    # 1. Log in the format every service shares.
    configure_logging("prestart", settings.PROJECT_LOG_LEVEL)

    # 2. Wait for the database to accept connections.
    wait_for_db(engine)

    # 3. Compare the newest revision in `app/alembic/versions/` with the one the
    # database records in `alembic_version`. A new database has none.
    config = Config(ALEMBIC_INI)
    head = ScriptDirectory.from_config(config).get_current_head()
    with engine.connect() as connection:
        current = MigrationContext.configure(connection).get_current_revision()

    # 4. Apply every revision between the two, in order.
    if current == head:
        logger.info("Database is up to date at %s", head)
    else:
        logger.info("Migrating the database from %s to %s", current, head)
        command.upgrade(config, "head")


if __name__ == "__main__":
    main()
