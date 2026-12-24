"""Settings shared by the ISBNWatch services.

Each service's `Settings` inherits these classes and adds its own sections, then
creates the instance it needs, so importing this module never reads the
environment.
"""

from typing import Literal

from pydantic import EmailStr, HttpUrl, SecretStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class ProjectSettings(BaseSettings):
    """Settings for where a service runs, and who runs it."""

    model_config = SettingsConfigDict(
        # Use top level .env file (one level above each package's folder)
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

    # Who to contact about this deployment's requests to other sites.
    PROJECT_EMAIL: EmailStr

    # Where this deployment's code lives, named in its requests to other sites.
    # A fork points it at the fork.
    PROJECT_URL: HttpUrl

    PROJECT_LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"]


class DatabaseSettings(BaseSettings):
    """Settings for reaching the database."""

    model_config = SettingsConfigDict(
        # Use top level .env file (one level above each package's folder)
        env_file="../.env",
        env_ignore_empty=True,
        extra="ignore",
    )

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
