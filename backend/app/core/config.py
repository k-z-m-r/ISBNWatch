"""Application settings, loaded from the environment and `.env`."""

from shared.config import DatabaseSettings, ProjectSettings


class Settings(ProjectSettings, DatabaseSettings):
    """Settings for the ISBNWatch backend.

    The `ENVIRONMENT`, Project and Postgres settings come from `ProjectSettings`
    and `DatabaseSettings`.
    """

    # ==========================================================================
    # Backend
    # ==========================================================================
    BACKEND_API_STR: str

    # ==========================================================================
    # Frontend
    # ==========================================================================
    FRONTEND_HOST: str


settings = Settings()
