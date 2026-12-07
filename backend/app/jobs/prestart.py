"""Prepare the database before the backend starts.

Waits for the database to accept connections, then creates any tables that
don't exist yet. Existing tables are left untouched.
"""

import asyncio
import logging

from sqlmodel import SQLModel

from app import models  # noqa: F401  # Registers the tables on `SQLModel.metadata`.
from app.core.db import engine, wait_for_db


async def prepare_db() -> None:
    """Wait for the database, then create any missing tables."""
    await wait_for_db(engine)
    async with engine.begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)
    await engine.dispose()


def main() -> None:
    """Prepare the database."""
    logging.basicConfig(level=logging.INFO)
    asyncio.run(prepare_db())


if __name__ == "__main__":
    main()
