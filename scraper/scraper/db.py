"""Database engine for the scraper."""

from sqlalchemy.ext.asyncio import create_async_engine

from scraper.config import settings

# Runs are hours apart, so check pooled connections are still alive before use.
engine = create_async_engine(settings.POSTGRES_URI, pool_pre_ping=True)
