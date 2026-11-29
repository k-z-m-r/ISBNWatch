"""Table models for books and their price history."""

from datetime import datetime

from sqlmodel import DateTime, Field, SQLModel


class Book(SQLModel, table=True):
    """A book, identified by its ISBN."""

    isbn: str = Field(
        primary_key=True,
        title="ISBN",
        description="The book's ISBN.",
    )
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


class PriceHistory(SQLModel, table=True):
    """One observed price for a book at a given time.

    Each row is identified by its `isbn` and `timestamp`.
    """

    isbn: str = Field(
        primary_key=True,
        foreign_key="book.isbn",
        title="ISBN",
        description="ISBN of the book this price is for.",
    )
    priceCents: int = Field(
        title="Price (cents)",
        description="The observed price, in cents.",
    )
    timestamp: datetime = Field(
        primary_key=True,
        sa_type=DateTime(timezone=True),
        title="Timestamp",
        description="When the price was fetched, with a time zone.",
    )
