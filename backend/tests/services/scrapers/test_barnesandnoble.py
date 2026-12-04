"""Tests for the Barnes & Noble scraper, against the live site.

These fail if Barnes & Noble changes its pages, which is the point: the
scraper needs updating when they do.
"""

import httpx
import pytest

from app.models.types import StoreFront
from app.services.scrapers import get_scraper
from app.services.scrapers.errors import BookNotFoundError, PriceScrapeError
from tests.constants import DUNE_ISBN, UNKNOWN_ISBN

# cspell: ignore barnesandnoble


def test_scrape() -> None:
    """A book Barnes & Noble sells has a positive price."""
    scraper = get_scraper(StoreFront.BARNES_AND_NOBLE)
    with httpx.Client(timeout=20) as client:
        assert scraper.scrape(DUNE_ISBN, client) > 0


@pytest.mark.parametrize(
    ("transport", "error"),
    [
        (None, BookNotFoundError),  # Live: an ISBN Barnes & Noble doesn't sell.
        (
            httpx.MockTransport(lambda _: httpx.Response(500)),
            PriceScrapeError,
        ),  # The site is down.
    ],
)
def test_scrape_errors(
    transport: httpx.MockTransport | None, error: type[PriceScrapeError]
) -> None:
    """Unsold books and failed requests raise the matching error."""
    scraper = get_scraper(StoreFront.BARNES_AND_NOBLE)
    with httpx.Client(transport=transport, timeout=20) as client:
        with pytest.raises(error):
            scraper.scrape(UNKNOWN_ISBN, client)
