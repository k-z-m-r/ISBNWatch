"""Table models for books and their price history."""

from datetime import UTC, datetime
from typing import Annotated

from pydantic import AfterValidator
from pydantic import Field as PydanticField
from sqlalchemy import CheckConstraint, DateTime, Dialect, PrimaryKeyConstraint
from sqlalchemy.types import TypeDecorator
from sqlmodel import Field, SQLModel

# cspell: ignore ondelete


class _UTCDateTime(TypeDecorator[datetime]):
    """A timezone-aware datetime column that is stored in UTC.

    SQLite has no time zone support and would drop the offset, so values are
    converted to UTC before saving and marked as UTC when loaded. A naive
    `datetime` is rejected.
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
        """Mark a loaded datetime as UTC.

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


_ISBN = Annotated[
    str,
    AfterValidator(_normalize_isbn),
    PydanticField(title="ISBN", description="An ISBN-13."),
]


class BookCreate(SQLModel):
    """A book's ISBN."""

    isbn: _ISBN


class BookPublic(BookCreate):
    """A book as returned by the API."""

    title: str = Field(
        title="Title",
        description="The book's title.",
    )
    author: str = Field(
        title="Author",
        description="The book's author.",
    )
    description: str | None = Field(
        default=None,
        title="Description",
        description="A description of the book.",
    )
    imageUrl: str | None = Field(
        default=None,
        title="Image URL",
        description="URL of the book's cover image.",
    )


class Book(BookPublic, table=True):
    """A book, identified by its ISBN."""

    __table_args__ = (PrimaryKeyConstraint("isbn"),)


class PricePoint(SQLModel):
    """A price observed at a given time."""

    priceCents: int = Field(
        ge=0,
        title="Price (cents)",
        description="The observed price, in cents.",
    )
    timestamp: datetime = Field(
        sa_type=_UTCDateTime,
        title="Timestamp",
        description="When the price was fetched, in UTC.",
    )


class PriceHistory(PricePoint, table=True):
    """One observed price for a book at a given time.

    Each row is identified by its `isbn` and `timestamp`.
    """

    __table_args__ = (
        PrimaryKeyConstraint("isbn", "timestamp"),
        CheckConstraint('"priceCents" >= 0', name="priceCents_non_negative"),
    )

    isbn: _ISBN = Field(foreign_key="book.isbn", ondelete="CASCADE")


class PriceHistoryPublic(SQLModel):
    """A book's price history as returned by the API."""

    isbn: _ISBN
    prices: list[PricePoint] = Field(
        title="Prices",
        description="The book's observed prices.",
    )
