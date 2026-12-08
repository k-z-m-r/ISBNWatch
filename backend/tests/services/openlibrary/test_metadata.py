"""Tests for fetching book metadata, using Open Library live."""

import httpx
import pytest

from app.api.deps import USER_AGENT
from app.services.openlibrary.errors import (
    IncompleteRecordError,
    OpenLibraryError,
    OpenLibraryUnreachableError,
    RecordNotFoundError,
)
from app.services.openlibrary.metadata import fetch_metadata
from tests.constants import DUNE_ISBN13, UNKNOWN_ISBN


def test_fetch_metadata() -> None:
    """A book on Open Library has a title and an author."""
    headers = {"User-Agent": USER_AGENT}
    with httpx.Client(timeout=10, headers=headers) as client:
        metadata = fetch_metadata(DUNE_ISBN13, client)
    assert metadata.title
    assert metadata.author


@pytest.mark.parametrize(
    ("transport", "error"),
    [
        (None, RecordNotFoundError),  # Live: an ISBN Open Library doesn't have.
        (
            httpx.MockTransport(lambda _: httpx.Response(500)),
            OpenLibraryUnreachableError,
        ),  # The site is down.
        (
            httpx.MockTransport(
                lambda _: httpx.Response(
                    200, json={"title": "Dune", "works": [{"key": "/works/OL1W"}]}
                )
            ),
            IncompleteRecordError,
        ),  # Every request gets this edition, so its work has no authors.
        (
            httpx.MockTransport(lambda _: httpx.Response(200, json={"title": "Dune"})),
            IncompleteRecordError,
        ),  # The edition has no work.
    ],
)
def test_fetch_metadata_errors(
    transport: httpx.MockTransport | None, error: type[OpenLibraryError]
) -> None:
    """Missing, unreachable and incomplete records raise the matching error."""
    with httpx.Client(transport=transport, timeout=10) as client:
        with pytest.raises(error):
            fetch_metadata(UNKNOWN_ISBN, client)
