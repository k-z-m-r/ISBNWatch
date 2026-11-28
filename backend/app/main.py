from app.api.routes import utils
from app.core.config import settings
from fastapi import FastAPI
from fastapi.routing import APIRoute


def custom_generate_unique_id(route: APIRoute) -> str:
    return f"{route.tags[0]}-{route.name}"


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.BACKEND_API_STR}/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
)

app.include_router(utils.router, prefix=settings.BACKEND_API_STR)
