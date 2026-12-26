"""Request and response models for a book's price history."""

from typing import Self
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, model_validator
from pydantic import Field as PydanticField
from sqlmodel import Field, SQLModel

from app.models.books import BookPublic
from shared.models.prices import PriceHistoryBase
from shared.models.types import ISBN, Condition, StoreFront


class PriceFilters(BaseModel):
    """Which book's prices to get, and when they were fetched."""

    isbn: ISBN
    since: AwareDatetime | None = PydanticField(
        default=None,
        title="Since",
        description="Only get prices fetched at or after this time.",
    )
    until: AwareDatetime | None = PydanticField(
        default=None,
        title="Until",
        description="Only get prices fetched before this time.",
    )

    @model_validator(mode="after")
    def _check_range(self) -> Self:
        """Require `since` to be no later than `until`.

        Returns:
            The filters.
        """
        if (
            self.since is not None
            and self.until is not None
            and self.since > self.until
        ):
            raise ValueError("since must not be after until")
        return self


class PricePoint(PriceHistoryBase):
    """A price observed at a given time, as returned by the API."""

    id: UUID = Field(
        title="ID",
        description="The price's unique ID.",
    )


class StoreFrontPrices(SQLModel):
    """A store front, a condition, and the prices observed there in it."""

    storeFront: StoreFront = Field(
        title="Store Front",
        description="The store the prices were fetched from.",
    )
    condition: Condition = Field(
        title="Condition",
        description="The condition of the books the prices are for.",
    )
    prices: list[PricePoint] = Field(
        title="Prices",
        description="The prices observed at the store front in the condition.",
    )


class PriceHistoryPublic(BookPublic):
    """A book and its price history as returned by the API."""

    storeFronts: list[StoreFrontPrices] = Field(
        title="Store Fronts",
        description="The book's observed prices, grouped by store front and condition.",
    )
