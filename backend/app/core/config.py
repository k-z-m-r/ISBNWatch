"""Application settings, loaded from the environment and `.env`."""

from typing import Literal, Self

from pydantic import SecretStr, computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

# cspell: ignore drivername

_DBDriver = Literal["sqlite", "postgresql"]

# Connection settings that only some drivers use.
_DB_CONNECTION_SETTINGS = frozenset({"DB_HOST", "DB_PORT", "DB_USER", "DB_PASSWORD"})

# The connection settings each driver requires. The rest must be left unset.
_REQUIRED_DB_SETTINGS: dict[_DBDriver, frozenset[str]] = {
    "sqlite": frozenset(),
    "postgresql": _DB_CONNECTION_SETTINGS,
}

# Driver-specific query parameters added to `DB_URI`.
_DB_URI_QUERY: dict[_DBDriver, dict[str, str]] = {
    "sqlite": {},
    # Without a timeout, one attempt to reach a dead host can hang for minutes,
    # stalling `wait_for_db` between retries.
    "postgresql": {"connect_timeout": "5"},
}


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
    DB_DRIVER: _DBDriver
    DB_NAME: str
    # Only set these for drivers that use them (see `_REQUIRED_DB_SETTINGS`).
    DB_HOST: str | None = None
    DB_PORT: int | None = None
    DB_USER: str | None = None
    DB_PASSWORD: SecretStr | None = None

    @model_validator(mode="after")
    def _check_db_settings(self) -> Self:
        """Require exactly the connection settings that `DB_DRIVER` uses."""
        required = _REQUIRED_DB_SETTINGS[self.DB_DRIVER]
        is_set = {
            name for name in _DB_CONNECTION_SETTINGS if getattr(self, name) is not None
        }
        if missing := required - is_set:
            msg = f"DB_DRIVER={self.DB_DRIVER} requires {', '.join(sorted(missing))} to be set"
            raise ValueError(msg)
        if unused := is_set - required:
            msg = f"DB_DRIVER={self.DB_DRIVER} requires {', '.join(sorted(unused))} to be unset"
            raise ValueError(msg)
        return self

    @computed_field
    @property
    def DB_URI(self) -> str:
        """SQLAlchemy connection URI, built from the `DB_*` settings."""
        return URL.create(
            drivername=self.DB_DRIVER,
            username=self.DB_USER,
            password=self.DB_PASSWORD.get_secret_value() if self.DB_PASSWORD else None,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
            query=_DB_URI_QUERY[self.DB_DRIVER],
        ).render_as_string(hide_password=False)


settings = Settings()
