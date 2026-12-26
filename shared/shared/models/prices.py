"""Table models for book price history."""

from uuid import UUID, uuid7

from pydantic import AwareDatetime, computed_field
from sqlalchemy import CheckConstraint, Enum, Index
from sqlmodel import Field, SQLModel

from shared.models.types import ISBN13, Condition, StoreFront


class PriceHistoryBase(SQLModel):
    """A price's fields, shared by the table and the API's price models."""

    priceCents: int = Field(
        ge=0,
        title="Price (cents)",
        description="The observed price, in cents.",
    )
    shippingCents: int = Field(
        ge=0,
        title="Shipping (cents)",
        description="The observed shipping cost, in cents.",
    )
    listingUrl: str = Field(
        title="Listing URL",
        description="The URL of the listing the price was observed on.",
    )
    timestamp: AwareDatetime = Field(
        title="Timestamp",
        description="When the price was fetched, in UTC.",
    )

    @computed_field(
        title="Total (cents)",
        description="The price plus shipping, in cents.",
    )
    @property
    def totalCents(self) -> int:
        """The price plus shipping, in cents."""
        return self.priceCents + self.shippingCents


class PriceHistory(PriceHistoryBase, table=True):
    """One observed price for a book from a store front at a given time."""

    __table_args__ = (
        CheckConstraint('"priceCents" >= 0', name="priceCents_non_negative"),
        CheckConstraint('"shippingCents" >= 0', name="shippingCents_non_negative"),
        # Prices are read for one book over a time range.
        Index("price_history_isbn_timestamp", "isbn", "timestamp"),
    )

    id: UUID = Field(
        default_factory=uuid7,
        primary_key=True,
        title="ID",
        description="The price's unique ID.",
    )
    isbn: ISBN13 = Field(foreign_key="book.isbn", ondelete="CASCADE")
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
    condition: Condition = Field(
        sa_type=Enum(
            Condition,
            native_enum=False,
            length=255,
            validate_strings=True,
            values_callable=lambda condition: [member.value for member in condition],
        ),
        title="Condition",
        description="The condition of the book the price is for.",
    )
