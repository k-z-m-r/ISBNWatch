"""Tests for the scraper's health server."""

import httpx
import pytest

from scraper.health import start_health_server


@pytest.mark.anyio
async def test_health_server() -> None:
    """Any request gets `200 OK`."""
    async with await start_health_server(port=0) as server:
        _, port = server.sockets[0].getsockname()[:2]
        async with httpx.AsyncClient() as client:
            response = await client.get(f"http://127.0.0.1:{port}/")
    assert response.status_code == httpx.codes.OK
