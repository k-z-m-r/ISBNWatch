"""Request and response models for books."""

from uuid import UUID

from pydantic import Field as PydanticField
from pydantic import field_validator
from sqlmodel import Field, SQLModel

from app.models.pagination import Pagination
from shared.models.books import BookBase
from shared.models.types import ISBN


class BookCreate(SQLModel):
    """A book's ISBN."""

    isbn: ISBN


class BookPublic(BookBase):
    """A book as returned by the API."""

    id: UUID = Field(
        title="ID",
        description="The book's unique ID.",
    )


class BookFilters(Pagination):
    """Which books to get, and the page of them.

    Each filter matches its whole field, ignoring case, with `*` as a wildcard.
    """

    title: str | None = PydanticField(
        default=None,
        title="Title",
        description="Only get books whose title is this. Use * as a wildcard.",
    )
    author: str | None = PydanticField(
        default=None,
        title="Author",
        description="Only get books whose author is this. Use * as a wildcard.",
    )
    isbn: str | None = PydanticField(
        default=None,
        title="ISBN",
        description=(
            "Only get books whose ISBN-13 is this, ignoring hyphens and spaces. "
            "Use * as a wildcard."
        ),
    )

    @field_validator("isbn")
    @classmethod
    def _strip_isbn(cls, value: str | None) -> str | None:
        """Drop the hyphens and spaces ISBNs are often written with.

        Args:
            value: The ISBN filter, if given.

        Returns:
            The filter, without hyphens or spaces.
        """
        return None if value is None else "".join(value.split()).replace("-", "")
