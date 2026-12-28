"""Scraper settings, loaded from the environment and `.env`."""

from typing import Literal, Self

from pydantic import EmailStr, SecretStr, computed_field, model_validator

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

    # Each run makes one eBay search per active eBay interest in each condition,
    # so two, and eBay allows 5,000 searches a day, so keep those searches times
    # runs a day under that. Each run warns when they aren't.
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

    # ==========================================================================
    # Email (optional)
    # ==========================================================================
    SMTP_HOST: str | None = None
    SMTP_PORT: int | None = None

    # STARTTLS (usually port 587), implicit TLS (usually port 465), or plain,
    # unencrypted, as for Mailpit in dev.
    SMTP_SECURITY: Literal["starttls", "ssl", "plain"] | None = None

    # Left unset for a server that doesn't need a login.
    SMTP_USER: str | None = None
    SMTP_PASSWORD: SecretStr | None = None

    EMAILS_FROM_EMAIL: EmailStr | None = None
    EMAILS_FROM_NAME: str | None = None

    # Who the alerts go to.
    EMAILS_TO_EMAIL: EmailStr | None = None

    @model_validator(mode="after")
    def _check_email(self) -> Self:
        """Require the email server settings together, and the login's too.

        Returns:
            The settings.
        """
        server = (
            self.SMTP_HOST,
            self.SMTP_PORT,
            self.SMTP_SECURITY,
            self.EMAILS_FROM_EMAIL,
            self.EMAILS_TO_EMAIL,
        )
        if any(server) != all(server):
            raise ValueError(
                "Set all of SMTP_HOST, SMTP_PORT, SMTP_SECURITY, EMAILS_FROM_EMAIL "
                "and EMAILS_TO_EMAIL, or none"
            )
        if bool(self.SMTP_USER) != bool(self.SMTP_PASSWORD):
            raise ValueError("Set both SMTP_USER and SMTP_PASSWORD, or neither")
        return self

    @computed_field
    @property
    def EMAILS_ENABLED(self) -> bool:
        """Whether the email server, its security and addresses are set."""
        return self.SMTP_HOST is not None


settings = Settings()
