"""Entry point for the ISBNWatch FastAPI application."""

from fastapi import FastAPI
from fastapi.routing import APIRoute

from app.api.routes import books, interests, prices, utils
from app.core.config import settings
from shared.logging import configure_logging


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

# 2. Create the app, with its OpenAPI schema under the API's prefix.
app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.BACKEND_API_STR}/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
)

# 3. Add each group of routes under the API's prefix.
app.include_router(books.router, prefix=settings.BACKEND_API_STR)
app.include_router(prices.router, prefix=settings.BACKEND_API_STR)
app.include_router(interests.router, prefix=settings.BACKEND_API_STR)
app.include_router(utils.router, prefix=settings.BACKEND_API_STR)
