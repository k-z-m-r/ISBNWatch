"""Table models for books."""

from typing import TYPE_CHECKING
from uuid import UUID, uuid7

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel

from shared.models.types import ISBN13

if TYPE_CHECKING:
    from shared.models.interests import PriceInterest
    from shared.models.prices import PriceHistory


class BookBase(SQLModel):
    """A book's fields, shared by the table and the API's book models."""

    isbn: ISBN13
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


class Book(BookBase, table=True):
    """A book. No two books have the same ISBN."""

    __table_args__ = (UniqueConstraint("isbn", name="book_isbn_key"),)

    id: UUID = Field(
        default_factory=uuid7,
        primary_key=True,
        title="ID",
        description="The book's unique ID.",
    )

    # The database deletes a book's prices and interests with it, so the ORM
    # leaves them be.
    prices: list[PriceHistory] = Relationship(passive_deletes="all")
    interests: list[PriceInterest] = Relationship(passive_deletes="all")
