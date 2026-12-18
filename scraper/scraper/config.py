"""Scraper settings, loaded from the environment and `.env`."""

from typing import Self

from pydantic import SecretStr, model_validator

from shared.config import DatabaseSettings, ProjectSettings


class Settings(ProjectSettings, DatabaseSettings):
    """Settings for the ISBNWatch scraper.

    The `ENVIRONMENT`, Project and Postgres settings come from `ProjectSettings`
    and `DatabaseSettings`.
    """

    # ==========================================================================
    # Scraper
    # ==========================================================================
    SCRAPER_HEALTH_PORT: int

    # Each run makes one eBay search per active eBay interest, and eBay allows
    # 5,000 searches a day, so keep active eBay interests times runs a day
    # under that. Each run warns when they don't.
    SCRAPER_INTERVAL_MINUTES: int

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
