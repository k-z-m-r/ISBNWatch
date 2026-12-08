"""Table models for book price history."""

# cspell: ignore ondelete

from datetime import datetime

from pydantic import computed_field
from sqlalchemy import CheckConstraint, Enum, PrimaryKeyConstraint
from sqlmodel import Field, SQLModel

from shared.models.types import ISBN13, StoreFront, UTCDateTime


class PriceHistoryBase(SQLModel):
    """A price's fields, shared by the table and the API's price models."""

    priceCents: int = Field(
        ge=0,
        title="Price (cents)",
        description="The observed price, in cents.",
    )
    shippingCents: int = Field(
        default=0,
        ge=0,
        title="Shipping (cents)",
        description="The observed shipping cost, in cents.",
    )
    timestamp: datetime = Field(
        sa_type=UTCDateTime,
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
        PrimaryKeyConstraint("isbn", "storeFront", "timestamp"),
        CheckConstraint('"priceCents" >= 0', name="priceCents_non_negative"),
        CheckConstraint('"shippingCents" >= 0', name="shippingCents_non_negative"),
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
