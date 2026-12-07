"""Tests for fetching book metadata, using Open Library live."""

import httpx
import pytest

from app.services.openlibrary.errors import (
    IncompleteRecordError,
    OpenLibraryError,
    OpenLibraryUnreachableError,
    RecordNotFoundError,
)
from app.services.openlibrary.metadata import fetch_metadata
from tests.constants import DUNE_ISBN, UNKNOWN_ISBN


@pytest.mark.anyio
async def test_fetch_metadata() -> None:
    """A book on Open Library has a title and an author."""
    async with httpx.AsyncClient(timeout=10) as client:
        metadata = await fetch_metadata(DUNE_ISBN, client)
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
@pytest.mark.anyio
async def test_fetch_metadata_errors(
    transport: httpx.MockTransport | None, error: type[OpenLibraryError]
) -> None:
    """Missing, unreachable and incomplete records raise the matching error."""
    async with httpx.AsyncClient(transport=transport, timeout=10) as client:
        with pytest.raises(error):
            await fetch_metadata(UNKNOWN_ISBN, client)
