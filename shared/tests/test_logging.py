"""Tests for the shared logging setup."""

import logging
import re

import pytest

from shared.logging import configure_logging


def test_configure_logging(capsys: pytest.CaptureFixture[str]) -> None:
    """Each message is one line on stderr, with its time, level, service and logger."""
    configure_logging("test", "INFO")

    logging.getLogger("demo").info("Added %s", "Dune")
    logging.getLogger("demo").debug("Hidden below INFO")

    assert re.fullmatch(
        r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d{4} INFO \[test demo\] Added Dune\n",
        capsys.readouterr().err,
    )
