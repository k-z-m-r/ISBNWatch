"""Application settings, loaded from the environment and `.env`."""

from typing import Literal, Self

from pydantic import SecretStr, computed_field, model_validator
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

    # ==========================================================================
    # eBay (optional)
    # ==========================================================================
    EBAY_CLIENT_ID: str | None = None
    EBAY_CLIENT_SECRET: SecretStr | None = None
    # Temporary: remove once Production keys are in use.
    EBAY_SANDBOX: bool = False

    @model_validator(mode="after")
    def _check_ebay_keys(self) -> Self:
        """Require both eBay keys, or neither.

        Returns:
            The settings.
        """
        if bool(self.EBAY_CLIENT_ID) != bool(self.EBAY_CLIENT_SECRET):
            raise ValueError(
                "Set both EBAY_CLIENT_ID and EBAY_CLIENT_SECRET, or neither"
            )
        return self


settings = Settings()
