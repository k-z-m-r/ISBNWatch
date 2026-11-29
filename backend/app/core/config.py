"""Application settings, loaded from the environment and `.env`."""

from typing import Literal, Self

from pydantic import computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    """Settings for the ISBNWatch backend."""

    model_config = SettingsConfigDict(
        # Use top level .env file (one level above ./backend/)
        env_file="../.env",
        env_ignore_empty=True,
        extra="ignore",
    )

    # ==========================================================================
    # Project
    # ==========================================================================
    PROJECT_NAME: str

    # ==========================================================================
    # Backend
    # ==========================================================================
    BACKEND_API_STR: str

    # ==========================================================================
    # DB
    # ==========================================================================
    DB_DRIVER: Literal["sqlite", "postgresql"]
    DB_NAME: str
    # Not used by file-based databases such as SQLite, so they may be left empty.
    DB_HOST: str | None = None
    DB_PORT: int | None = None
    DB_USER: str | None = None
    DB_PASSWORD: str | None = None

    @model_validator(mode="after")
    def _check_db_settings(self) -> Self:
        """Require the connection settings that `DB_DRIVER` needs."""
        match self.DB_DRIVER:
            case "sqlite":
                required = {}
            case "postgresql":
                required = {
                    "DB_HOST": self.DB_HOST,
                    "DB_PORT": self.DB_PORT,
                    "DB_USER": self.DB_USER,
                    "DB_PASSWORD": self.DB_PASSWORD,
                }
        missing = [name for name, value in required.items() if value is None]
        if missing:
            msg = f"DB_DRIVER={self.DB_DRIVER} requires {', '.join(missing)} to be set"
            raise ValueError(msg)
        return self

    @computed_field
    @property
    def DB_URI(self) -> str:
        """SQLAlchemy connection URI, built from the `DB_*` settings."""
        return URL.create(
            drivername=self.DB_DRIVER,
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
        ).render_as_string(hide_password=False)


settings = Settings()
