"""Tests for the scraper settings."""

import pytest
from pydantic import ValidationError

from scraper.config import Settings, settings


@pytest.mark.parametrize(
    ("client_id", "client_secret"), [("id", None), (None, "secret")]
)
def test_ebay_keys(client_id: str | None, client_secret: str | None) -> None:
    """Setting only one eBay key is rejected."""
    values = settings.model_dump() | {
        "EBAY_CLIENT_ID": client_id,
        "EBAY_CLIENT_SECRET": client_secret,
    }
    with pytest.raises(ValidationError, match="Set both"):
        Settings.model_validate(values)


# Every email setting that has to be set with the others.
EMAIL = {
    "SMTP_HOST": "smtp.example.com",
    "SMTP_PORT": 587,
    "SMTP_SECURITY": "starttls",
    "EMAILS_FROM_EMAIL": "from@example.com",
    "EMAILS_TO_EMAIL": "to@example.com",
}


@pytest.mark.parametrize("missing", EMAIL)
def test_email_server(missing: str) -> None:
    """Setting only some of the email server and addresses is rejected."""
    values = settings.model_dump() | EMAIL | {missing: None}
    with pytest.raises(ValidationError, match="Set all"):
        Settings.model_validate(values)


@pytest.mark.parametrize(("user", "password"), [("user", None), (None, "secret")])
def test_email_login(user: str | None, password: str | None) -> None:
    """Setting only one of the email login's user and password is rejected."""
    login = {"SMTP_USER": user, "SMTP_PASSWORD": password}
    values = settings.model_dump() | EMAIL | login
    with pytest.raises(ValidationError, match="Set both"):
        Settings.model_validate(values)


@pytest.mark.parametrize(("email", "expected"), [(EMAIL, True), ({}, False)])
def test_emails_enabled(email: dict[str, object], expected: bool) -> None:
    """Emails are enabled with the server and addresses set, and only then."""
    values = settings.model_dump() | dict.fromkeys(EMAIL) | email
    assert Settings.model_validate(values).EMAILS_ENABLED is expected
