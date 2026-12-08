"""Tests for the shared settings."""

from shared.config import DatabaseSettings


def test_postgres_uri() -> None:
    """The connection URI is built from the Postgres settings."""
    database = DatabaseSettings.model_validate(
        {
            "ENVIRONMENT": "dev",
            "POSTGRES_DB": "isbnwatch",
            "POSTGRES_HOST": "db",
            "POSTGRES_PORT": 5432,
            "POSTGRES_USER": "user",
            "POSTGRES_PASSWORD": "p@ss",
        }
    )
    assert database.POSTGRES_URI == (
        "postgresql+psycopg://user:p%40ss@db:5432/isbnwatch?connect_timeout=5"
    )
