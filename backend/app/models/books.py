"""Request and response models for books."""

from uuid import UUID

from pydantic import Field as PydanticField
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

    Each filter is a pattern for Postgres's `ILIKE`, found anywhere in the field:
    `*` and `%` match any run of characters, and `_` any one character.
    """

    title: str | None = PydanticField(
        default=None,
        title="Title",
        description=(
            "Only get books whose title contains this. `*` matches any run of "
            "characters."
        ),
    )
    author: str | None = PydanticField(
        default=None,
        title="Author",
        description=(
            "Only get books whose author contains this. `*` matches any run of "
            "characters."
        ),
    )
    isbn: str | None = PydanticField(
        default=None,
        title="ISBN",
        description=(
            "Only get books whose ISBN-13 contains this. `*` matches any run of "
            "characters."
        ),
    )
