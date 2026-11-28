"""Application settings, loaded from the environment and `.env`."""

from pydantic_settings import BaseSettings, SettingsConfigDict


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
    PROJECT_NAME: str = "ISBNWatch"

    # ==========================================================================
    # Backend
    # ==========================================================================
    BACKEND_API_STR: str = "/api/v1"


settings = Settings()
