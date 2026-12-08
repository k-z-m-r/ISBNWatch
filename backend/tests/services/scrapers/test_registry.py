"""Tests for looking up each store's scraper."""

import pytest
from pydantic import SecretStr

from app.core.config import Settings, settings
from app.services.scrapers.registry import get_scraper
from shared.models.types import StoreFront


@pytest.fixture(scope="module")
def configured() -> Settings:
    """Copy the settings, giving every optional store made-up keys.

    Returns:
        The copy. The shared settings are left unchanged.
    """
    return settings.model_copy(
        update={"EBAY_CLIENT_ID": "id", "EBAY_CLIENT_SECRET": SecretStr("secret")}
    )


@pytest.mark.parametrize("store_front", list(StoreFront))
def test_get_scraper(store_front: StoreFront, configured: Settings) -> None:
    """Every store front has a scraper that can be built."""
    get_scraper(store_front, configured)
