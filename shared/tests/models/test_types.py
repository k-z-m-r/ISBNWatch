"""Tests for the shared field types."""

from datetime import UTC, datetime, timedelta, timezone

import pytest
from pydantic import TypeAdapter, ValidationError
from sqlalchemy.dialects import postgresql

from shared.models.types import ISBN, ISBN10, ISBN13, UTCDateTime

EASTERN = timezone(timedelta(hours=-5))


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("0441172717", "9780441172719"),
        ("0-441-17271-7", "9780441172719"),
        ("080442957X", "9780804429573"),  # X check digit.
        ("080442957x", "9780804429573"),  # Lower case x.
    ],
)
def test_isbn10(value: str, expected: str) -> None:
    """A valid ISBN-10 is converted to its ISBN-13."""
    assert TypeAdapter(ISBN10).validate_python(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "044117271",  # Too short.
        "04411a2717",  # Not all digits.
        "04411X2717",  # X before the check digit.
        "044117271Y",  # Check digit isn't 0 to 9 or X.
        "0441172718",  # Wrong check digit.
    ],
)
def test_isbn10_invalid(value: str) -> None:
    """An invalid ISBN-10 is rejected."""
    with pytest.raises(ValidationError):
        TypeAdapter(ISBN10).validate_python(value)


@pytest.mark.parametrize(
    "value", ["9780441172719", "978-0-441-17271-9", " 978 0441172719 "]
)
def test_isbn13(value: str) -> None:
    """A valid ISBN-13 is normalized to 13 digits."""
    assert TypeAdapter(ISBN13).validate_python(value) == "9780441172719"


@pytest.mark.parametrize(
    "value",
    [
        "978044117271",  # Too short.
        "97804411727a9",  # Not all digits.
        "1234567890128",  # Wrong prefix.
        "9780441172718",  # Wrong check digit.
    ],
)
def test_isbn13_invalid(value: str) -> None:
    """An invalid ISBN-13 is rejected."""
    with pytest.raises(ValidationError):
        TypeAdapter(ISBN13).validate_python(value)


@pytest.mark.parametrize("value", ["0441172717", "9780441172719"])
def test_isbn(value: str) -> None:
    """An ISBN-10 or ISBN-13 gives the same ISBN-13."""
    assert TypeAdapter(ISBN).validate_python(value) == "9780441172719"


@pytest.mark.parametrize(
    ("value", "error"),
    [
        ("044117271", "10 or 13 characters"),  # Neither length.
        ("0441172718", "ISBN-10 check digit"),  # Checked as an ISBN-10.
        ("9780441172718", "ISBN-13 check digit"),  # Checked as an ISBN-13.
    ],
)
def test_isbn_invalid(value: str, error: str) -> None:
    """An invalid ISBN is rejected with the error for its length."""
    with pytest.raises(ValidationError, match=error):
        TypeAdapter(ISBN).validate_python(value)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, None),
        (datetime(2026, 1, 1, 7, tzinfo=EASTERN), datetime(2026, 1, 1, 12, tzinfo=UTC)),
        (datetime(2026, 1, 1, 12), datetime(2026, 1, 1, 12, tzinfo=UTC)),
    ],
)
def test_utc_datetime(value: datetime | None, expected: datetime | None) -> None:
    """Loaded datetimes come back in UTC, and saved ones are converted to UTC."""
    column = UTCDateTime()
    dialect = postgresql.dialect()
    loaded = column.process_result_value(value, dialect)
    assert loaded == expected
    if loaded is not None:
        assert loaded.tzinfo == UTC
    if value is not None and value.tzinfo is None:
        with pytest.raises(ValueError, match="no time zone"):
            column.process_bind_param(value, dialect)
    else:
        assert column.process_bind_param(value, dialect) == expected
