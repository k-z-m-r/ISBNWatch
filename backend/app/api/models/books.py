"""Table models for books and their price history."""

from datetime import UTC, datetime

from pydantic import field_validator
from sqlalchemy import DateTime, Dialect, PrimaryKeyConstraint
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


class BookCreate(SQLModel):
    """A book's ISBN."""

    isbn: str = Field(
        primary_key=True,
        title="ISBN",
        description="The book's ISBN-13.",
    )

    @field_validator("isbn")
    @classmethod
    def _check_isbn(cls, value: str) -> str:
        """Check that a value is a valid ISBN-13.

        Args:
            value: The ISBN, which may contain hyphens or spaces.

        Returns:
            The ISBN as 13 digits.
        """
        isbn = value.replace("-", "").replace(" ", "")
        if len(isbn) != 13 or not (isbn.isascii() and isbn.isdigit()):
            msg = "ISBN must have 13 digits"
            raise ValueError(msg)
        weighted_sum = sum(
            int(digit) * (3 if i % 2 else 1) for i, digit in enumerate(isbn)
        )
        if weighted_sum % 10 != 0:
            msg = "ISBN check digit is wrong"
            raise ValueError(msg)
        return isbn


class BookPublic(BookCreate):
    """A book as returned by the API, with all of its stored metadata."""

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


class PricePoint(SQLModel):
    """A price observed at a given time."""

    priceCents: int = Field(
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

    __table_args__ = (PrimaryKeyConstraint("isbn", "timestamp"),)

    isbn: str = Field(
        foreign_key="book.isbn",
        ondelete="CASCADE",
        title="ISBN",
        description="ISBN-13 of the book this price is for.",
    )


class PriceHistoryPublic(SQLModel):
    """A book's price history as returned by the API."""

    isbn: str = Field(
        title="ISBN",
        description="ISBN-13 of the book these prices are for.",
    )
    prices: list[PricePoint] = Field(
        title="Prices",
        description="The book's observed prices.",
    )
