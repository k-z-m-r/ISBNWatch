"""Tests for the scraper settings."""

import pytest
from pydantic import ValidationError

from scraper.config import Settings, settings


@pytest.mark.parametrize(
    ("client_id", "client_secret"), [("id", None), (None, "secret")]
)
def test_ebay_keys(client_id: str | None, client_secret: str | None) -> None:
    """Setting only one eBay key is rejected."""
    values = settings.model_dump() | {
        "EBAY_CLIENT_ID": client_id,
        "EBAY_CLIENT_SECRET": client_secret,
    }
    with pytest.raises(ValidationError, match="Set both"):
        Settings.model_validate(values)


def test_scrape_interval_missing() -> None:
    """The scrape interval is required."""
    values = settings.model_dump(exclude={"SCRAPER_INTERVAL_MINUTES"})
    with pytest.raises(ValidationError, match="SCRAPER_INTERVAL_MINUTES"):
        Settings.model_validate(values)
