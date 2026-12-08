"""Field types shared by the table models."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import AfterValidator
from pydantic import Field as PydanticField
from sqlalchemy import DateTime, Dialect
from sqlalchemy.types import TypeDecorator


def _isbn10_to_isbn13(value: str) -> str:
    """Check that a value is a valid ISBN-10, and convert it to its ISBN-13.

    Args:
        value: The ISBN-10, which may contain hyphens or whitespace.

    Returns:
        The matching ISBN-13, as 13 digits.
    """
    isbn = "".join(value.split()).replace("-", "").upper()
    digits, check = isbn[:-1], isbn[-1:]
    if len(isbn) != 10 or not (digits.isascii() and digits.isdigit()):
        msg = "ISBN-10 must have 9 digits and a check digit"
        raise ValueError(msg)
    if check not in "0123456789X":
        msg = "ISBN-10 check digit must be 0 to 9 or X"
        raise ValueError(msg)

    # Weights run from 10 down to 1, and an X check digit counts as 10.
    weighted_sum = sum(int(digit) * (10 - i) for i, digit in enumerate(digits))
    weighted_sum += 10 if check == "X" else int(check)
    if weighted_sum % 11 != 0:
        msg = "ISBN-10 check digit is wrong"
        raise ValueError(msg)

    isbn13 = "978" + digits
    return isbn13 + _isbn13_check_digit(isbn13)


def _isbn13_check_digit(digits: str) -> str:
    """Compute the check digit of an ISBN-13.

    Args:
        digits: The ISBN-13's first 12 digits.

    Returns:
        The check digit.
    """
    weighted_sum = sum(
        int(digit) * (3 if i % 2 else 1) for i, digit in enumerate(digits)
    )
    return str((10 - weighted_sum % 10) % 10)


def _normalize_isbn13(value: str) -> str:
    """Check that a value is a valid ISBN-13.

    Args:
        value: The ISBN-13, which may contain hyphens or whitespace.

    Returns:
        The ISBN-13 as 13 digits.
    """
    isbn = "".join(value.split()).replace("-", "")
    if len(isbn) != 13 or not (isbn.isascii() and isbn.isdigit()):
        msg = "ISBN-13 must have 13 digits"
        raise ValueError(msg)
    if not isbn.startswith(("978", "979")):
        msg = "ISBN-13 must start with 978 or 979"
        raise ValueError(msg)
    if isbn[-1] != _isbn13_check_digit(isbn[:-1]):
        msg = "ISBN-13 check digit is wrong"
        raise ValueError(msg)
    return isbn


def _normalize_isbn(value: str) -> str:
    """Check that a value is a valid ISBN-10 or ISBN-13, and get its ISBN-13.

    Args:
        value: The ISBN, which may contain hyphens or whitespace.

    Returns:
        The ISBN-13, as 13 digits.
    """
    match len("".join(value.split()).replace("-", "")):
        case 10:
            return _isbn10_to_isbn13(value)
        case 13:
            return _normalize_isbn13(value)
        case _:
            msg = "ISBN must have 10 or 13 characters"
            raise ValueError(msg)


ISBN10 = Annotated[
    str,
    AfterValidator(_isbn10_to_isbn13),
    PydanticField(title="ISBN-10", description="An ISBN-10."),
]

ISBN13 = Annotated[
    str,
    AfterValidator(_normalize_isbn13),
    PydanticField(title="ISBN-13", description="An ISBN-13."),
]

ISBN = Annotated[
    str,
    AfterValidator(_normalize_isbn),
    PydanticField(title="ISBN", description="An ISBN-10 or ISBN-13."),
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
