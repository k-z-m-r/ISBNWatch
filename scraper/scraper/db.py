"""Database engine for the scraper."""

from sqlalchemy.ext.asyncio import create_async_engine

from scraper.config import settings

engine = create_async_engine(settings.POSTGRES_URI)
