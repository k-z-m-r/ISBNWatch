"""The HTTP client the backend calls other services with."""

from importlib.metadata import version

import httpx

# Identify ISBNWatch with a link and a contact, as Open Library asks of its
# API users.
USER_AGENT = (
    f"ISBNWatch/{version('isbnwatch-backend')} "
    "(+https://github.com/k-z-m-r/ISBNWatch; jeremykazimer@gmail.com)"
)


def open_client() -> httpx.Client:
    """Open an HTTP client, identified as ISBNWatch.

    Returns:
        The client. The caller closes it.
    """
    return httpx.Client(timeout=10, headers={"User-Agent": USER_AGENT})
