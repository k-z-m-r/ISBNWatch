"""Table models for books, their price history and price interests."""

from datetime import UTC, datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Dialect,
    Enum,
    PrimaryKeyConstraint,
)
from sqlalchemy.types import TypeDecorator
from sqlmodel import Field, Relationship, SQLModel

from app.api.models.types import ISBN
from app.services.prices.storefront import StoreFront

# cspell: ignore ondelete


class BookCreate(SQLModel):
    """A book's ISBN."""

    isbn: ISBN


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
    imageUrl: str | None = Field(
        default=None,
        title="Image URL",
        description="URL of the book's cover image.",
    )


class Book(BookPublic, table=True):
    """A book, identified by its ISBN."""

    __table_args__ = (PrimaryKeyConstraint("isbn"),)

    # The database deletes a book's prices and interests with it, so the ORM
    # leaves them be.
    prices: list[PriceHistory] = Relationship(passive_deletes="all")
    interests: list[PriceInterest] = Relationship(passive_deletes="all")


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
    """One observed price for a book from a store front at a given time."""

    __table_args__ = (
        PrimaryKeyConstraint("isbn", "storeFront", "timestamp"),
        CheckConstraint('"priceCents" >= 0', name="priceCents_non_negative"),
    )

    isbn: ISBN = Field(foreign_key="book.isbn", ondelete="CASCADE")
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


class StoreFrontPrices(SQLModel):
    """A store front and the prices observed there."""

    storeFront: StoreFront = Field(
        title="Store Front",
        description="The store the prices were fetched from.",
    )
    prices: list[PricePoint] = Field(
        title="Prices",
        description="The prices observed at the store front.",
    )


class PriceHistoryPublic(BookPublic):
    """A book and its price history as returned by the API."""

    storeFronts: list[StoreFrontPrices] = Field(
        title="Store Fronts",
        description="The book's observed prices, grouped by store front.",
    )


class PriceInterestCreate(SQLModel):
    """The store fronts to track a book's price at."""

    storeFronts: list[StoreFront] = Field(
        min_length=1,
        title="Store Fronts",
        description="The stores to track the book's price at.",
    )


class PriceInterestPublic(SQLModel):
    """An interest in a book's price at a store front."""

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
        description="The store to track the price at.",
    )
    startDateTime: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_type=_UTCDateTime,
        title="Start",
        description="When tracking started, in UTC.",
    )
    endDateTime: datetime | None = Field(
        default=None,
        sa_type=_UTCDateTime,
        title="End",
        description="When tracking ended, in UTC, or `None` if still active.",
    )


class PriceInterest(PriceInterestPublic, table=True):
    """An interest in a book's price at a store front over a period of time."""

    __table_args__ = (
        PrimaryKeyConstraint("isbn", "storeFront", "startDateTime"),
        CheckConstraint(
            '"endDateTime" IS NULL OR "endDateTime" > "startDateTime"',
            name="endDateTime_after_startDateTime",
        ),
    )

    isbn: ISBN = Field(foreign_key="book.isbn", ondelete="CASCADE")
