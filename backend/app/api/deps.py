"""Dependencies shared by the routes."""

from collections.abc import AsyncGenerator
from typing import Annotated

import httpx
from fastapi import Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import Settings, settings
from app.core.db import engine


async def get_http_client() -> AsyncGenerator[httpx.AsyncClient]:
    """Open an HTTP client for one request.

    Yields:
        The client, closed once the request finishes.
    """
    async with httpx.AsyncClient(timeout=10) as client:
        yield client


HTTPClientDep = Annotated[httpx.AsyncClient, Depends(get_http_client)]


async def get_session() -> AsyncGenerator[AsyncSession]:
    """Open a database session for one request.

    Yields:
        The session, closed once the request finishes.
    """
    # Keep saved objects loaded after commit so returning them needs no query.
    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_settings() -> Settings:
    """Get the application settings.

    Returns:
        The settings.
    """
    return settings


SettingsDep = Annotated[Settings, Depends(get_settings)]
