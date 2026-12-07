"""Tests for the utility routes."""

import httpx
import pytest
from fastapi import status


@pytest.mark.anyio
async def test_health_check(client: httpx.AsyncClient) -> None:
    """The health check reports that the service is up."""
    response = await client.get("/utils/health-check/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() is True
