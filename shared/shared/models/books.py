"""Table models for books."""

from typing import TYPE_CHECKING

from sqlalchemy import PrimaryKeyConstraint
from sqlmodel import Field, Relationship, SQLModel

from shared.models.types import ISBN

if TYPE_CHECKING:
    from shared.models.interests import PriceInterest
    from shared.models.prices import PriceHistory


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
    imageUrl: str | None = Field(
        title="Image URL",
        description="URL of the book's cover image.",
    )


class Book(BookPublic, table=True):
    """A book, identified by its ISBN."""

    __table_args__ = (PrimaryKeyConstraint("isbn"),)

    # The database deletes a book's prices and interests with it, so the ORM
    # leaves them be.
    prices: list[PriceHistory] = Relationship(passive_deletes="all")
    interests: list[PriceInterest] = Relationship(passive_deletes="all")
