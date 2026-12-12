"""Entry point for the ISBNWatch FastAPI application."""

from fastapi import FastAPI
from fastapi.routing import APIRoute
from starlette.middleware.cors import CORSMiddleware

from app.api.routes import books, interests, prices, utils
from app.core.config import settings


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
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_HOST],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(books.router, prefix=settings.BACKEND_API_STR)
app.include_router(prices.router, prefix=settings.BACKEND_API_STR)
app.include_router(interests.router, prefix=settings.BACKEND_API_STR)
app.include_router(utils.router, prefix=settings.BACKEND_API_STR)
