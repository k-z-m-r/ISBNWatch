"""The HTTP client for the stores."""

import httpx

# Identify ISBNWatch, with a link and a contact, to the stores it scrapes.
USER_AGENT = (
    "ISBNWatch (+https://github.com/k-z-m-r/ISBNWatch; jeremykazimer@gmail.com)"
)


def open_client() -> httpx.AsyncClient:
    """Open an HTTP client for the stores, identified as ISBNWatch.

    Returns:
        The client. The caller closes it.
    """
    return httpx.AsyncClient(timeout=20, headers={"User-Agent": USER_AGENT})
