"""Table models for books and their price history."""

from datetime import UTC, datetime

from sqlalchemy import DateTime, Dialect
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


class BookBase(SQLModel):
    """A book's ISBN."""

    isbn: str = Field(
        primary_key=True,
        title="ISBN",
        description="The book's ISBN-13.",
    )


class BookRead(BookBase):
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


class Book(BookRead, table=True):
    """A book, identified by its ISBN."""


class PriceHistory(SQLModel, table=True):
    """One observed price for a book at a given time.

    Each row is identified by its `isbn` and `timestamp`.
    """

    isbn: str = Field(
        primary_key=True,
        foreign_key="book.isbn",
        ondelete="CASCADE",
        title="ISBN",
        description="ISBN-13 of the book this price is for.",
    )
    priceCents: int = Field(
        title="Price (cents)",
        description="The observed price, in cents.",
    )
    timestamp: datetime = Field(
        primary_key=True,
        sa_type=_UTCDateTime,
        title="Timestamp",
        description="When the price was fetched, in UTC.",
    )
