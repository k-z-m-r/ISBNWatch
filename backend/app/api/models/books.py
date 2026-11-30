"""Table models for books."""

from sqlalchemy import PrimaryKeyConstraint
from sqlmodel import Field, SQLModel

from app.api.models.types import ISBN


class BookCreate(SQLModel):
    """A book's ISBN."""

    isbn: ISBN


class BookPublic(BookCreate):
    """A book as returned by the API."""

    title: str = Field(
        title="Title",
        description="The book's title.",
    )
    author: str = Field(
        title="Author",
        description="The book's author.",
    )
    description: str | None = Field(
        default=None,
        title="Description",
        description="A description of the book.",
    )
    imageUrl: str | None = Field(
        default=None,
        title="Image URL",
        description="URL of the book's cover image.",
    )


class Book(BookPublic, table=True):
    """A book, identified by its ISBN."""

    __table_args__ = (PrimaryKeyConstraint("isbn"),)
