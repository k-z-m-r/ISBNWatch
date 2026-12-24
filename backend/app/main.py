"""Entry point for the ISBNWatch FastAPI application."""

import logging

from fastapi import FastAPI
from fastapi.routing import APIRoute

from app.api.routes import books, interests, prices, utils
from app.core.config import settings
from shared.logging import configure_logging, log_as


def custom_generate_unique_id(route: APIRoute) -> str:
    """Generate an OpenAPI operation ID from a route's first tag and name.

    Args:
        route: The route to generate an ID for.

    Returns:
        The operation ID, formatted as `<tag>-<name>`.
    """
    return f"{route.tags[0]}-{route.name}"


# 1. Log in the format every service shares.
configure_logging("backend", settings.PROJECT_LOG_LEVEL)

# 2. Send uvicorn's lines to the shared format, instead of the handlers
# `fastapi run` gives its loggers, and log each request at DEBUG.
for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
    uvicorn_logger = logging.getLogger(name)
    uvicorn_logger.handlers.clear()
    uvicorn_logger.propagate = True
log_as("uvicorn.access", "DEBUG")

# 3. Create the app, with its OpenAPI schema under the API's prefix.
app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.BACKEND_API_STR}/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
)

# 4. Add each group of routes under the API's prefix.
app.include_router(books.router, prefix=settings.BACKEND_API_STR)
app.include_router(prices.router, prefix=settings.BACKEND_API_STR)
app.include_router(interests.router, prefix=settings.BACKEND_API_STR)
app.include_router(utils.router, prefix=settings.BACKEND_API_STR)
