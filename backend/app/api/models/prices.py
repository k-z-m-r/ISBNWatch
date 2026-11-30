"""Table models for book price history."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import AfterValidator, HttpUrl, TypeAdapter
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Dialect,
    Enum,
    PrimaryKeyConstraint,
)
from sqlalchemy.types import TypeDecorator
from sqlmodel import Field, SQLModel

from app.api.models.books import BookPublic
from app.api.models.types import ISBN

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


class StoreFront(StrEnum):
    """A store that prices are fetched from."""

    BARNES_AND_NOBLE = "Barnes and Noble"


_HTTP_URL = TypeAdapter(HttpUrl)


def _validate_url(value: str) -> str:
    """Check that a value is an HTTP or HTTPS URL.

    Args:
        value: The URL.

    Returns:
        The normalized URL.
    """
    return str(_HTTP_URL.validate_python(value))


class PricePoint(SQLModel):
    """A price observed at a store front at a given time."""

    storeFront: StoreFront = Field(
        sa_type=Enum(
            StoreFront,
            native_enum=False,
            length=255,
            validate_strings=True,
            values_callable=lambda store_front: [
                member.value for member in store_front
            ],
        ),
        title="Store Front",
        description="The store the price was fetched from.",
    )
    priceCents: int = Field(
        ge=0,
        title="Price (cents)",
        description="The observed price, in cents.",
    )
    url: Annotated[str, AfterValidator(_validate_url)] = Field(
        title="URL",
        description="URL of the page the price was fetched from.",
    )
    timestamp: datetime = Field(
        sa_type=_UTCDateTime,
        title="Timestamp",
        description="When the price was fetched, in UTC.",
    )


class PriceHistory(PricePoint, table=True):
    """One observed price for a book from a store front at a given time.

    Each row is identified by its `isbn`, `storeFront` and `timestamp`.
    """

    __table_args__ = (
        PrimaryKeyConstraint("isbn", "storeFront", "timestamp"),
        CheckConstraint('"priceCents" >= 0', name="priceCents_non_negative"),
    )

    isbn: ISBN = Field(foreign_key="book.isbn", ondelete="CASCADE")


class PriceHistoryPublic(BookPublic):
    """A book and its price history as returned by the API."""

    prices: list[PricePoint] = Field(
        title="Prices",
        description="The book's observed prices.",
    )
