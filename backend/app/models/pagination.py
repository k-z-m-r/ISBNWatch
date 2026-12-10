"""Request and response models for paging through lists."""

from pydantic import BaseModel, Field


class Pagination(BaseModel):
    """The page of results to get."""

    offset: int = Field(
        default=0,
        ge=0,
        title="Offset",
        description="The number of results to skip.",
    )
    limit: int = Field(
        default=20,
        ge=1,
        le=100,
        title="Limit",
        description="The maximum number of results to get, from 1 to 100.",
    )


class Paginated[Page](BaseModel):
    """A page of results."""

    count: int = Field(
        title="Count",
        description="The total number of results, on every page.",
    )
    items: list[Page] = Field(
        title="Items",
        description="The results on this page.",
    )
