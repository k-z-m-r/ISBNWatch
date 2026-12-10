"""Request and response models for paging through lists."""

from typing import Any, Self

from pydantic import BaseModel, Field
from sqlmodel import Session, func, select
from sqlmodel.sql.expression import SelectOfScalar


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

    @classmethod
    def fetch(
        cls, session: Session, statement: SelectOfScalar[Any], pagination: Pagination
    ) -> Self:
        """Get a page of a query's results, and count all of them.

        Args:
            session: The database session.
            statement: The query, already filtered and ordered.
            pagination: The page to get.

        Returns:
            The page, with each result converted to the item model.
        """
        count = session.exec(
            select(func.count()).select_from(statement.subquery())
        ).one()
        items = session.exec(
            statement.offset(pagination.offset).limit(pagination.limit)
        ).all()
        return cls.model_validate(
            {"count": count, "items": items}, from_attributes=True
        )
