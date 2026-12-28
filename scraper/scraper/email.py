"""Emails from the scraper, sent through the SMTP server in the settings."""

import smtplib
import ssl
from email.message import EmailMessage

from scraper.config import Settings

# Seconds to wait on the SMTP server, so a dead one can't hang a scrape.
TIMEOUT = 30


def open_server(settings: Settings) -> smtplib.SMTP:
    """Connect to the SMTP server in the settings, securing it and logging in.

    It blocks, so call it from async code through `asyncio.to_thread`.

    Args:
        settings: The application settings, with email enabled.

    Returns:
        The connected server. The caller closes it.
    """
    if not settings.EMAILS_ENABLED:
        raise ValueError("Email is not configured")

    # With email enabled, the settings' validator has required both.
    host, port = settings.SMTP_HOST, settings.SMTP_PORT
    assert host is not None and port is not None

    # Check the server's certificate, which smtplib doesn't do by default.
    context = ssl.create_default_context()
    if settings.SMTP_SECURITY == "ssl":
        server = smtplib.SMTP_SSL(host, port, timeout=TIMEOUT, context=context)
    else:
        server = smtplib.SMTP(host, port, timeout=TIMEOUT)

    # Close the connection if it can't be secured or logged in to.
    try:
        if settings.SMTP_SECURITY == "starttls":
            server.starttls(context=context)
        if settings.SMTP_USER is not None and settings.SMTP_PASSWORD is not None:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD.get_secret_value())
    except BaseException:
        server.close()
        raise
    return server


def send_email(
    server: smtplib.SMTP, sender: str, recipient: str, subject: str, body: str
) -> None:
    """Send a plain text email.

    It blocks until the server accepts the email, so call it from async code
    through `asyncio.to_thread`.

    Args:
        server: The connected SMTP server, from `open_server`.
        sender: The From address, with a name if wanted, such as
            "ISBNWatch <alerts@example.com>".
        recipient: The To address.
        subject: The email's subject.
        body: The email's text.
    """
    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)

    server.send_message(message)
