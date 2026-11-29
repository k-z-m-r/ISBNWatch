"""Entry point for the ISBNWatch FastAPI application."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.routing import APIRoute
from sqlmodel import SQLModel

# TODO: Register table models without importing each models module here by hand.
from app.api.models import books  # noqa: F401  # Registers the tables on `SQLModel.metadata`.
from app.api.routes import utils
from app.core.config import settings
from app.core.db import engine, wait_for_db


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    """Prepare the database before serving requests, and close it on shutdown.

    Waits for the database, then creates any tables that don't exist yet.

    Args:
        _app: The FastAPI application (unused).

    Yields:
        Control to FastAPI while the application runs.
    """
    wait_for_db(engine)
    SQLModel.metadata.create_all(engine)
    yield
    engine.dispose()


def custom_generate_unique_id(route: APIRoute) -> str:
    """Generate an OpenAPI operation ID from a route's first tag and name.

    Args:
        route: The route to generate an ID for.

    Returns:
        The operation ID, formatted as `<tag>-<name>`.
    """
    return f"{route.tags[0]}-{route.name}"


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.BACKEND_API_STR}/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
    lifespan=lifespan,
)

app.include_router(utils.router, prefix=settings.BACKEND_API_STR)
