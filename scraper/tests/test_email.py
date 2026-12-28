"""Tests for sending email, against the Mailpit the dev stack runs."""

import asyncio
import os
import smtplib
import ssl
from collections.abc import AsyncGenerator
from email.utils import formataddr
from typing import Any
from uuid import uuid4

import httpx2
import pytest
from pydantic import SecretStr

from scraper.config import Settings, settings
from scraper.email import open_server, send_email

# Mailpit's API, under the path its inbox is served at.
MAILPIT_API = f"http://mailpit:{os.environ.get('MAILPIT_PORT')}/mailpit/api/v1"

# Every test email's sender, recipient and text.
SENDER = formataddr(("ISBNWatch", "alerts@example.com"))
RECIPIENT = "reader@example.com"
BODY = "Prices dropped."


@pytest.fixture
def mailpit() -> Settings:
    """Copy the settings, sending email to Mailpit without TLS or a login.

    Returns:
        The copy. The shared settings are left unchanged.
    """
    return settings.model_copy(
        update={
            "SMTP_HOST": "mailpit",
            # Mailpit listens on `SMTP_PORT`, or its default without it.
            "SMTP_PORT": settings.SMTP_PORT or 1025,
            "SMTP_SECURITY": "plain",
            "SMTP_USER": None,
            "SMTP_PASSWORD": None,
        }
    )


@pytest.fixture
async def inbox() -> AsyncGenerator[httpx2.AsyncClient]:
    """Open a client for Mailpit's API.

    Yields:
        The client.
    """
    async with httpx2.AsyncClient(base_url=MAILPIT_API) as client:
        yield client


@pytest.fixture
async def subject(inbox: httpx2.AsyncClient) -> AsyncGenerator[str]:
    """Make a subject no other email has, and delete its emails after the test.

    Args:
        inbox: The client for Mailpit's API.

    Yields:
        The subject.
    """
    subject = f"test-{uuid4().hex}"
    yield subject

    # Only this test's emails, so the rest of the inbox stays. Without IDs,
    # Mailpit deletes every email.
    ids = [email["ID"] for email in await search(inbox, subject)]
    if ids:
        await inbox.request("DELETE", "/messages", json={"IDs": ids})


async def search(inbox: httpx2.AsyncClient, subject: str) -> list[dict[str, Any]]:
    """Find the emails Mailpit has received with a subject.

    Args:
        inbox: The client for Mailpit's API.
        subject: The subject to look for.

    Returns:
        A summary of each email found.
    """
    response = await inbox.get("/search", params={"query": subject})
    return response.json()["messages"]


def send(settings: Settings, subject: str) -> None:
    """Send a test email through the server in the settings.

    Args:
        settings: The settings, pointing the email at Mailpit.
        subject: The email's subject.
    """
    with open_server(settings) as server:
        send_email(server, SENDER, RECIPIENT, subject, BODY)


@pytest.mark.parametrize(
    ("user", "password"), [(None, None), ("user", SecretStr("secret"))]
)
@pytest.mark.anyio
async def test_send_email(
    mailpit: Settings,
    inbox: httpx2.AsyncClient,
    subject: str,
    user: str | None,
    password: SecretStr | None,
) -> None:
    """An email arrives with its sender, recipient, subject and text."""
    login = mailpit.model_copy(update={"SMTP_USER": user, "SMTP_PASSWORD": password})
    await asyncio.to_thread(send, login, subject)

    (found,) = await search(inbox, subject)
    email = (await inbox.get(f"/message/{found['ID']}")).json()

    assert email["From"] == {"Name": "ISBNWatch", "Address": "alerts@example.com"}
    assert [to["Address"] for to in email["To"]] == [RECIPIENT]
    assert email["Subject"] == subject
    assert email["Text"].strip() == BODY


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
    disabled = settings.model_copy(update={"SMTP_HOST": None})
    with pytest.raises(ValueError, match="not configured"):
        open_server(disabled)
