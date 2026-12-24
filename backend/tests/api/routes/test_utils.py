"""Tests for the utility routes."""

from fastapi import status
from fastapi.testclient import TestClient


def test_health_check(client: TestClient) -> None:
    """The health check reports that the service is up."""
    response = client.get("/utils/health-check/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() is True
