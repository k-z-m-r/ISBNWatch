"""Field types shared by the table models."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import AfterValidator
from pydantic import Field as PydanticField
from sqlalchemy import DateTime, Dialect
from sqlalchemy.types import TypeDecorator


def _normalize_isbn(value: str) -> str:
    """Check that a value is a valid ISBN-13.

    Args:
        value: The ISBN, which may contain hyphens or whitespace.

    Returns:
        The ISBN as 13 digits.
    """
    isbn = "".join(value.split()).replace("-", "")
    if len(isbn) != 13 or not (isbn.isascii() and isbn.isdigit()):
        msg = "ISBN must have 13 digits"
        raise ValueError(msg)
    if not isbn.startswith(("978", "979")):
        msg = "ISBN must start with 978 or 979"
        raise ValueError(msg)
    weighted_sum = sum(int(digit) * (3 if i % 2 else 1) for i, digit in enumerate(isbn))
    if weighted_sum % 10 != 0:
        msg = "ISBN check digit is wrong"
        raise ValueError(msg)
    return isbn


ISBN = Annotated[
    str,
    AfterValidator(_normalize_isbn),
    PydanticField(title="ISBN", description="An ISBN-13."),
]


class UTCDateTime(TypeDecorator[datetime]):
    """A timezone-aware datetime column that is stored in UTC.

    Values are converted to UTC before saving and when loaded, since Postgres
    returns them in the session's time zone. A naive `datetime` is rejected.
    """

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(
        self, value: datetime | None, dialect: Dialect
    ) -> datetime | None:
        """Convert a datetime to UTC before saving it.

        Args:
            value: The datetime to save.
            dialect: The database dialect in use (unused).

        Returns:
            The datetime in UTC.
        """
        del dialect

        if value is None:
            return None
        if value.tzinfo is None:
            msg = f"Naive datetime {value!r} has no time zone"
            raise ValueError(msg)
        return value.astimezone(UTC)

    def process_result_value(
        self, value: datetime | None, dialect: Dialect
    ) -> datetime | None:
        """Convert a loaded datetime to UTC.

        Args:
            value: The datetime as loaded from the database.
            dialect: The database dialect in use (unused).

        Returns:
            The datetime in UTC.
        """
        del dialect

        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)


class StoreFront(StrEnum):
    """A store that prices are fetched from."""

    BARNES_AND_NOBLE = "Barnes and Noble"
    EBAY = "eBay"
