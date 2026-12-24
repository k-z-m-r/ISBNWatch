"""Request and response models for interests in tracking a book's price."""

from uuid import UUID

from pydantic import Field as PydanticField
from sqlmodel import Field, SQLModel

from app.models.pagination import Pagination
from shared.models.interests import PriceInterestBase
from shared.models.types import ISBN, ISBN13, StoreFront


class PriceInterestCreate(SQLModel):
    """A book and the store fronts to track its price at."""

    isbn: ISBN
    storeFronts: list[StoreFront] = Field(
        min_length=1,
        title="Store Fronts",
        description="The stores to track the book's price at.",
    )


class PriceInterestPublic(PriceInterestBase):
    """An interest in a book's price at a store front, as returned by the API."""

    id: UUID = Field(
        title="ID",
        description="The interest's unique ID.",
    )
    isbn: ISBN13


class PriceInterestFilters(Pagination):
    """Which interests to get, and the page of them."""

    isbn: ISBN | None = PydanticField(
        default=None,
        title="ISBN",
        description="Only get this book's interests.",
    )
    active: bool | None = PydanticField(
        default=None,
        title="Active",
        description="Only get interests that are, or aren't, being tracked.",
    )


class PriceInterestUpdate(SQLModel):
    """Whether to track an interest's price."""

    active: bool = Field(
        title="Active",
        description="Whether to track the price.",
    )
