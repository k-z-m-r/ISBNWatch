"""Application settings, loaded from the environment and `.env`."""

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
    DB_NAME: str
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASSWORD: SecretStr

    @computed_field
    @property
    def DB_URI(self) -> str:
        """SQLAlchemy connection URI, built from the `DB_*` settings."""
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.DB_USER,
            password=self.DB_PASSWORD.get_secret_value(),
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
            # Without a timeout, one attempt to reach a dead host can hang for
            # minutes, stalling `wait_for_db` between retries.
            query={"connect_timeout": "5"},
        ).render_as_string(hide_password=False)


settings = Settings()
