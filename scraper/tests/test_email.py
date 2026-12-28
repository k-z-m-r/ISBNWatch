"""Tests for sending email, against the Mailpit the dev stack runs."""

import asyncio
import smtplib
import ssl

import httpx2
import pytest
from pydantic import SecretStr

from scraper.config import Settings, settings
from scraper.email import open_server, send_email


@pytest.mark.parametrize(
    ("user", "password"), [(None, None), ("user", SecretStr("secret"))]
)
@pytest.mark.anyio
async def test_send_email(
    mailpit: Settings,
    inbox: httpx2.AsyncClient,
    marker: str,
    user: str | None,
    password: SecretStr | None,
) -> None:
    """An email arrives with its sender, recipient, subject and text."""
    login = mailpit.model_copy(update={"SMTP_USER": user, "SMTP_PASSWORD": password})
    with await asyncio.to_thread(open_server, login) as server:
        await asyncio.to_thread(
            send_email,
            server,
            "ISBNWatch <alerts@example.com>",
            "reader@example.com",
            marker,
            "Prices dropped.",
        )

    search = await inbox.get("/search", params={"query": marker})
    (found,) = search.json()["messages"]
    email = (await inbox.get(f"/message/{found['ID']}")).json()

    assert email["From"] == {"Name": "ISBNWatch", "Address": "alerts@example.com"}
    assert [to["Address"] for to in email["To"]] == ["reader@example.com"]
    assert email["Subject"] == marker
    assert email["Text"].strip() == "Prices dropped."


@pytest.mark.parametrize(
    ("security", "error"),
    [("starttls", smtplib.SMTPNotSupportedError), ("ssl", ssl.SSLError)],
)
@pytest.mark.anyio
async def test_open_server_without_tls(
    mailpit: Settings, security: str, error: type[Exception]
) -> None:
    """A server without TLS is refused when TLS is asked for, not used anyway."""
    secured = mailpit.model_copy(update={"SMTP_SECURITY": security})
    with pytest.raises(error):
        await asyncio.to_thread(open_server, secured)


def test_open_server_not_configured() -> None:
    """Without the email settings, no server is opened."""
    with pytest.raises(ValueError, match="not configured"):
        open_server(settings.model_copy(update={"SMTP_HOST": None}))
