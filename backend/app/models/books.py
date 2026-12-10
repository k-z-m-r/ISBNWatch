"""Request and response models for books."""

from uuid import UUID

from sqlmodel import Field, SQLModel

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
