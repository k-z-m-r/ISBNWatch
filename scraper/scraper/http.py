"""The HTTP client for the stores."""

import httpx2

from scraper.config import settings

# Identify ISBNWatch, with a link and a contact, to the stores it scrapes.
USER_AGENT = (
    f"{settings.PROJECT_NAME} (+{settings.PROJECT_URL}; {settings.PROJECT_EMAIL})"
)


def open_client() -> httpx2.AsyncClient:
    """Open an HTTP client for the stores, identified as ISBNWatch.

    Returns:
        The client. The caller closes it.
    """
    return httpx2.AsyncClient(timeout=20, headers={"User-Agent": USER_AGENT})
