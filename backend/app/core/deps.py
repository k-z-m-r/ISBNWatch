"""Dependencies shared by the routes."""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from app.core.db import engine


def get_session() -> Generator[Session]:
    """Open a database session for one request.

    Yields:
        The session, closed once the request finishes.
    """
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
