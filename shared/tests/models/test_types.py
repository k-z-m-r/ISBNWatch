"""Tests for the shared field types."""

from datetime import UTC, datetime, timedelta, timezone

import pytest
from pydantic import TypeAdapter, ValidationError
from sqlalchemy.dialects import postgresql

from shared.models.types import ISBN, UTCDateTime

EASTERN = timezone(timedelta(hours=-5))


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("9780441172719", "9780441172719"),
        ("978-0-441-17271-9", "9780441172719"),
        (" 978 0441172719 ", "9780441172719"),
        ("978044117271", None),  # Too short.
        ("97804411727a9", None),  # Not all digits.
        ("1234567890128", None),  # Wrong prefix.
        ("9780441172718", None),  # Wrong check digit.
    ],
)
def test_isbn(value: str, expected: str | None) -> None:
    """Valid ISBNs are normalized to 13 digits, and invalid ones are rejected."""
    adapter = TypeAdapter(ISBN)
    if expected is None:
        with pytest.raises(ValidationError):
            adapter.validate_python(value)
    else:
        assert adapter.validate_python(value) == expected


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
