"""Tests for looking up each store's scraper."""

import pytest

from app.core.config import settings
from app.models.types import StoreFront
from app.services.scrapers.base import PriceScraper
from app.services.scrapers.registry import get_scraper


@pytest.mark.parametrize("store_front", list(StoreFront))
def test_get_scraper(store_front: StoreFront) -> None:
    """Every store front has a scraper."""
    assert isinstance(get_scraper(store_front, settings), PriceScraper)
