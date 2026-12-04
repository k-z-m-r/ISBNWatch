"""Prepare the database before the backend starts.

Waits for the database to accept connections, then creates any tables that
don't exist yet. Existing tables are left untouched.
"""

import logging

from sqlmodel import SQLModel

from app.api import models  # noqa: F401  # Registers the tables on `SQLModel.metadata`.
from app.core.db import engine, wait_for_db


def main() -> None:
    """Wait for the database, then create any missing tables."""
    logging.basicConfig(level=logging.INFO)
    wait_for_db(engine)
    SQLModel.metadata.create_all(engine)


if __name__ == "__main__":
    main()
