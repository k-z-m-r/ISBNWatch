"""Application settings, loaded from the environment and `.env`."""

from typing import Literal

from pydantic import SecretStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

# cspell: ignore drivername, psycopg


class Settings(BaseSettings):
    """Settings for the ISBNWatch backend."""

    model_config = SettingsConfigDict(
        # Use top level .env file (one level above ./backend/)
        env_file="../.env",
        env_ignore_empty=True,
        extra="ignore",
    )

    # Set by the compose files, not `.env`.
    ENVIRONMENT: Literal["dev", "prod"]

    # ==========================================================================
    # Project
    # ==========================================================================
    PROJECT_NAME: str

    # ==========================================================================
    # Backend
    # ==========================================================================
    BACKEND_API_STR: str

    # ==========================================================================
    # Postgres
    # ==========================================================================
    POSTGRES_DB: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_USER: str
    POSTGRES_PASSWORD: SecretStr

    @computed_field
    @property
    def POSTGRES_URI(self) -> str:
        """SQLAlchemy connection URI, built from the `POSTGRES_*` settings."""
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD.get_secret_value(),
            host=self.POSTGRES_HOST,
            port=self.POSTGRES_PORT,
            database=self.POSTGRES_DB,
            # Without a timeout, one attempt to reach a dead host can hang for
            # minutes, stalling `wait_for_db` between retries.
            query={"connect_timeout": "5"},
        ).render_as_string(hide_password=False)


settings = Settings()
