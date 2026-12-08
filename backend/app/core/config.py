"""Application settings, loaded from the environment and `.env`."""

from typing import Self

from pydantic import SecretStr, model_validator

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

    # ==========================================================================
    # eBay (optional)
    # ==========================================================================
    EBAY_CLIENT_ID: str | None = None
    EBAY_CLIENT_SECRET: SecretStr | None = None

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
