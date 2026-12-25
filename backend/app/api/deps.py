"""Dependencies shared by the routes."""

from collections.abc import Generator
from typing import Annotated

import httpx2
from fastapi import Depends
from sqlmodel import Session

from app.core.db import engine
from app.core.http import open_client


def get_http_client() -> Generator[httpx2.Client]:
    """Open an HTTP client for one request.

    Yields:
        The client, closed once the request finishes.
    """
    with open_client() as client:
        yield client


HTTPClientDep = Annotated[httpx2.Client, Depends(get_http_client)]


def get_session() -> Generator[Session]:
    """Open a database session for one request.

    Yields:
        The session, closed once the request finishes.
    """
    # Keep saved objects loaded after commit so returning them needs no query.
    with Session(engine, expire_on_commit=False) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
