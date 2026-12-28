"""Tests for sending email, against the Mailpit the dev stack runs."""

import os
import smtplib
import ssl
from collections.abc import Iterator
from uuid import uuid4

import httpx2
import pytest
from pydantic import SecretStr

from scraper.config import Settings, settings
from scraper.email import open_server, send_email
from scraper.scrape import PriceDrop, email_drops
from shared.models.types import Condition, StoreFront

# Mailpit's API, under the path its inbox is served at.
MAILPIT_API = f"http://mailpit:{os.environ.get('MAILPIT_PORT')}/mailpit/api/v1"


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
            "EMAILS_FROM_EMAIL": "alerts@example.com",
            "EMAILS_FROM_NAME": "ISBNWatch",
            "EMAILS_TO_EMAIL": "reader@example.com",
        }
    )


@pytest.fixture
def marker() -> Iterator[str]:
    """Make text no other email has, and delete its emails after the test.

    A test puts it in the emails it sends, to find them among the rest.

    Yields:
        The text.
    """
    marker = f"test-{uuid4().hex}"
    yield marker

    # Only this test's emails, so the rest of the inbox stays. Without IDs,
    # Mailpit deletes every email.
    search = httpx2.get(f"{MAILPIT_API}/search", params={"query": marker})
    ids = [email["ID"] for email in search.json()["messages"]]
    if ids:
        httpx2.request("DELETE", f"{MAILPIT_API}/messages", json={"IDs": ids})


def received(text: str) -> dict:
    """Get the one email Mailpit has received with some text in it.

    Args:
        text: Text only that email has.

    Returns:
        The email, as Mailpit's API gives it.
    """
    search = httpx2.get(f"{MAILPIT_API}/search", params={"query": text})
    (found,) = search.json()["messages"]
    return httpx2.get(f"{MAILPIT_API}/message/{found['ID']}").json()


@pytest.mark.parametrize(
    ("user", "password"), [(None, None), ("user", SecretStr("secret"))]
)
def test_send_email(
    mailpit: Settings, marker: str, user: str | None, password: SecretStr | None
) -> None:
    """An email arrives with its sender, recipient, subject and text."""
    login = mailpit.model_copy(update={"SMTP_USER": user, "SMTP_PASSWORD": password})
    with open_server(login) as server:
        send_email(
            server,
            "ISBNWatch <alerts@example.com>",
            "reader@example.com",
            marker,
            "Prices dropped.",
        )

    email = received(marker)
    assert email["From"] == {"Name": "ISBNWatch", "Address": "alerts@example.com"}
    assert [to["Address"] for to in email["To"]] == ["reader@example.com"]
    assert email["Subject"] == marker
    assert email["Text"].strip() == "Prices dropped."


@pytest.mark.parametrize(
    ("security", "error"),
    [("starttls", smtplib.SMTPNotSupportedError), ("ssl", ssl.SSLError)],
)
def test_open_server_without_tls(
    mailpit: Settings, security: str, error: type[Exception]
) -> None:
    """A server without TLS is refused when TLS is asked for, not used anyway."""
    with pytest.raises(error):
        open_server(mailpit.model_copy(update={"SMTP_SECURITY": security}))


def test_open_server_not_configured() -> None:
    """Without the email settings, no server is opened."""
    with pytest.raises(ValueError, match="not configured"):
        open_server(settings.model_copy(update={"SMTP_HOST": None}))


@pytest.mark.anyio
async def test_email_drops(mailpit: Settings, marker: str) -> None:
    """A run's drops all go in one email, each with its store, prices and listing."""
    await email_drops(
        mailpit,
        [
            PriceDrop(
                title=marker,
                author="Frank Herbert",
                storeFront=StoreFront.EBAY,
                condition=Condition.USED,
                previousCents=1299,
                currentCents=999,
                url="https://www.ebay.com/itm/999",
            ),
            PriceDrop(
                title=marker,
                author="Frank Herbert",
                storeFront=StoreFront.BARNES_AND_NOBLE,
                condition=Condition.NEW,
                previousCents=1899,
                currentCents=1599,
                url="https://www.barnesandnoble.com/s/1599",
            ),
        ],
    )

    email = received(marker)
    assert email["Subject"] == "ISBNWatch: Price drops"
    assert "eBay (Used): $12.99 to $9.99" in email["Text"]
    assert "Barnes and Noble (New): $18.99 to $15.99" in email["Text"]
    assert "https://www.ebay.com/itm/999" in email["Text"]


@pytest.mark.anyio
async def test_email_drops_fails(
    mailpit: Settings, caplog: pytest.LogCaptureFixture
) -> None:
    """A send that fails is logged, without failing the run."""
    drop = PriceDrop(
        title="Dune",
        author="Frank Herbert",
        storeFront=StoreFront.EBAY,
        condition=Condition.NEW,
        previousCents=1299,
        currentCents=999,
        url="https://www.ebay.com/itm/999",
    )
    await email_drops(
        mailpit.model_copy(update={"SMTP_HOST": "nowhere.invalid"}), [drop]
    )

    assert "Could not email the price drops" in caplog.text
