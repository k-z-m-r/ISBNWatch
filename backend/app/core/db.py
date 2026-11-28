"""Database engine and startup check for the Postgres database."""

import logging

from sqlalchemy import Engine
from sqlmodel import Session, create_engine, select
from tenacity import after_log, before_log, retry, stop_after_attempt, wait_fixed

from app.core.config import settings

logger = logging.getLogger(__name__)

engine = create_engine(str(settings.POSTGRES_URI))

MAX_TRIES = 60 * 5  # 5 minutes
WAIT_SECONDS = 1


@retry(
    stop=stop_after_attempt(MAX_TRIES),
    wait=wait_fixed(WAIT_SECONDS),
    before=before_log(logger, logging.INFO),
    after=after_log(logger, logging.WARNING),
)
def wait_for_db(db_engine: Engine) -> None:
    """Block until the database accepts connections.

    Runs `SELECT 1`, retrying every `WAIT_SECONDS` seconds for up to
    `MAX_TRIES` attempts.

    Args:
        db_engine: The engine to connect with.
    """
    with Session(db_engine) as session:
        session.exec(select(1))
