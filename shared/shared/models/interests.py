"""Table models for interests in tracking a book's price."""

# cspell: ignore ondelete

from sqlalchemy import Enum, PrimaryKeyConstraint
from sqlmodel import Field, SQLModel

from shared.models.types import ISBN, StoreFront


class PriceInterestCreate(SQLModel):
    """A book and the store fronts to track its price at."""

    isbn: ISBN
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
    active: bool = Field(
        title="Active",
        description="Whether the price is being tracked.",
    )


class PriceInterest(PriceInterestPublic, table=True):
    """An interest in a book's price at a store front."""

    __table_args__ = (PrimaryKeyConstraint("isbn", "storeFront"),)

    isbn: ISBN = Field(foreign_key="book.isbn", ondelete="CASCADE")
