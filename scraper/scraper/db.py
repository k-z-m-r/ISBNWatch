"""Database engine for the scraper."""

from sqlalchemy import create_engine

from scraper.config import settings

engine = create_engine(settings.POSTGRES_URI)
