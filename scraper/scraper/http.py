"""The HTTP client for the stores."""

import httpx

from scraper.config import settings

# Identify ISBNWatch, with a link and a contact, to the stores it scrapes.
USER_AGENT = (
    f"{settings.PROJECT_NAME} "
    f"(+https://github.com/k-z-m-r/ISBNWatch; {settings.PROJECT_EMAIL})"
)


def open_client() -> httpx.AsyncClient:
    """Open an HTTP client for the stores, identified as ISBNWatch.

    Returns:
        The client. The caller closes it.
    """
    return httpx.AsyncClient(timeout=20, headers={"User-Agent": USER_AGENT})
