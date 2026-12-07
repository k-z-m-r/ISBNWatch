"""Database engine and startup check."""

import logging

from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from tenacity import (
    after_log,
    before_log,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_fixed,
)

from app.core.config import settings

logger = logging.getLogger(__name__)

engine = create_async_engine(settings.POSTGRES_URI)

MAX_TRIES = 60 * 5  # 5 minutes
WAIT_SECONDS = 1


@retry(
    retry=retry_if_exception_type(OperationalError),
    stop=stop_after_attempt(MAX_TRIES),
    wait=wait_fixed(WAIT_SECONDS),
    before=before_log(logger, logging.INFO),
    after=after_log(logger, logging.WARNING),
    reraise=True,
)
async def wait_for_db(db_engine: AsyncEngine) -> None:
    """Wait until the database accepts connections.

    Runs `SELECT 1`, retrying every `WAIT_SECONDS` seconds for up to
    `MAX_TRIES` attempts.

    Args:
        db_engine: The engine to connect with.
    """
    async with db_engine.connect() as connection:
        await connection.execute(text("SELECT 1"))
