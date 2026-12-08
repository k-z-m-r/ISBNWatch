"""Application settings, loaded from the environment and `.env`."""

from shared.config import DatabaseSettings


class Settings(DatabaseSettings):
    """Settings for the ISBNWatch backend.

    The `ENVIRONMENT` and Postgres settings come from `DatabaseSettings`.
    """

    # ==========================================================================
    # Project
    # ==========================================================================
    PROJECT_NAME: str

    # ==========================================================================
    # Backend
    # ==========================================================================
    BACKEND_API_STR: str


settings = Settings()
