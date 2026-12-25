"""Request and response models for paging through sorted lists."""

from typing import Any, Self

from fastapi import HTTPException, status
from pydantic import BaseModel, Field
from sqlmodel import Session, func, select
from sqlmodel.sql.expression import SelectOfScalar


class Pagination(BaseModel):
    """The page of results to get, and their order."""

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
    sort: list[str] = Field(
        default_factory=list,
        title="Sort",
        description=(
            "The columns to sort by, in order, each with `-` in front to sort it"
            " descending, such as `sort=-title&sort=author`."
        ),
    )

    def apply(self, statement: SelectOfScalar[Any]) -> SelectOfScalar[Any]:
        """Narrow a query to this page, ordered by `sort`.

        Each name in `sort` becomes an `ORDER BY` term, such as `-title` as
        `title DESC`, then `offset` and `limit` pick the page.

        Args:
            statement: The query whose columns `sort` names.

        Returns:
            The query for this page.
        """
        columns = statement.selected_columns

        # Only the query's own columns, so nothing else reaches `ORDER BY`.
        unknown = [name for name in self.sort if name.removeprefix("-") not in columns]
        if unknown:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"Can't sort by {', '.join(unknown)}",
            )

        order = [
            columns[name[1:]].desc() if name.startswith("-") else columns[name].asc()
            for name in self.sort
        ]
        return statement.order_by(*order).offset(self.offset).limit(self.limit)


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
        """Get a page of a query's results, sorted, and count all of them.

        Args:
            session: The database session.
            statement: The query, already filtered.
            pagination: The page to get, and the columns to sort by.

        Returns:
            The page, with each result converted to the item model.
        """
        # The page first, so a bad `sort` is refused before any query runs.
        page = pagination.apply(statement)

        count = session.exec(
            select(func.count()).select_from(statement.subquery())
        ).one()
        items = session.exec(page).all()
        return cls.model_validate(
            {"count": count, "items": items}, from_attributes=True
        )
