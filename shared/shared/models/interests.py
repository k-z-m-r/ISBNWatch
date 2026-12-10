"""Table models for interests in tracking a book's price."""

from uuid import UUID, uuid7

from sqlalchemy import Enum, Index, text
from sqlmodel import Field, SQLModel

from shared.models.types import ISBN13, StoreFront


class PriceInterestBase(SQLModel):
    """An interest's fields, shared by the table and the API's interest models."""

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
    active: bool = Field(
        title="Active",
        description="Whether the price is being tracked.",
    )


class PriceInterest(PriceInterestBase, table=True):
    """An interest in a book's price at a store front."""

    __table_args__ = (
        # A book can have many inactive interests at a store front, but only one
        # active one.
        Index(
            "one_active_interest",
            "isbn",
            "storeFront",
            unique=True,
            postgresql_where=text("active"),
        ),
    )

    id: UUID = Field(
        default_factory=uuid7,
        primary_key=True,
        title="ID",
        description="The interest's unique ID.",
    )
    isbn: ISBN13 = Field(foreign_key="book.isbn", ondelete="CASCADE")
