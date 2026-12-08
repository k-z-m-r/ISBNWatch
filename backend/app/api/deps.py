"""Dependencies shared by the routes."""

from collections.abc import Generator
from typing import Annotated

import httpx
from fastapi import Depends
from sqlmodel import Session

from app.core.config import Settings, settings
from app.core.db import engine


def get_http_client() -> Generator[httpx.Client]:
    """Open an HTTP client for one request.

    Yields:
        The client, closed once the request finishes.
    """
    with httpx.Client(timeout=10) as client:
        yield client


HTTPClientDep = Annotated[httpx.Client, Depends(get_http_client)]


def get_session() -> Generator[Session]:
    """Open a database session for one request.

    Yields:
        The session, closed once the request finishes.
    """
    # Keep saved objects loaded after commit so returning them needs no query.
    with Session(engine, expire_on_commit=False) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


def get_settings() -> Settings:
    """Get the application settings.

    Returns:
        The settings.
    """
    return settings


SettingsDep = Annotated[Settings, Depends(get_settings)]
