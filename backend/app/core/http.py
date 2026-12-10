"""The HTTP client the backend calls other services with."""

import httpx

from app.core.config import settings

# Identify ISBNWatch with a link and a contact, as Open Library asks of its
# API users.
USER_AGENT = (
    f"{settings.PROJECT_NAME} "
    f"(+https://github.com/k-z-m-r/ISBNWatch; {settings.PROJECT_EMAIL})"
)


def open_client() -> httpx.Client:
    """Open an HTTP client, identified as ISBNWatch.

    Returns:
        The client. The caller closes it.
    """
    return httpx.Client(timeout=10, headers={"User-Agent": USER_AGENT})
