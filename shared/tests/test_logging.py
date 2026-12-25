"""Tests for the shared logging setup."""

import logging
import re

import pytest

from shared.logging import configure_logging, log_as


def test_configure_logging(capsys: pytest.CaptureFixture[str]) -> None:
    """Each message is one line on stderr, with its time, level, service and logger."""
    configure_logging("test", "INFO")

    logging.getLogger("demo").info("Added %s", "Dune")
    logging.getLogger("demo").debug("Hidden below INFO")

    assert re.fullmatch(
        r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d{4} INFO \[test demo\] Added Dune\n",
        capsys.readouterr().err,
    )


@pytest.mark.parametrize(
    ("level", "expected"),
    [("INFO", []), ("DEBUG", ["DEBUG [test chatty] Request sent"])],
)
def test_log_as(
    capsys: pytest.CaptureFixture[str], level: str, expected: list[str]
) -> None:
    """A logger's INFO lines logged as DEBUG only show at DEBUG."""
    configure_logging("test", level)
    log_as("chatty", "DEBUG")

    logging.getLogger("chatty").info("Request sent")

    # Each line without its time.
    lines = capsys.readouterr().err.splitlines()
    assert [line.split(" ", 1)[1] for line in lines] == expected


def test_configure_logging_http(capsys: pytest.CaptureFixture[str]) -> None:
    """httpx2's request lines show at DEBUG, and httpcore2's trace not at all."""
    configure_logging("test", "DEBUG")

    logging.getLogger("httpx2").info("HTTP Request: GET https://example.org")
    logging.getLogger("httpcore2.connection").debug("connect_tcp.started")

    # Each line without its time.
    lines = capsys.readouterr().err.splitlines()
    assert [line.split(" ", 1)[1] for line in lines] == [
        "DEBUG [test httpx2] HTTP Request: GET https://example.org"
    ]
