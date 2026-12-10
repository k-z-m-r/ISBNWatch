"""Response models for a book's price history."""

from uuid import UUID

from sqlmodel import Field, SQLModel

from app.models.books import BookPublic
from shared.models.prices import PriceHistoryBase
from shared.models.types import StoreFront


class PricePoint(PriceHistoryBase):
    """A price observed at a given time, as returned by the API."""

    id: UUID = Field(
        title="ID",
        description="The price's unique ID.",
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
