"""Table models for books."""

from typing import Annotated

from pydantic import AfterValidator
from pydantic import Field as PydanticField
from sqlalchemy import PrimaryKeyConstraint
from sqlmodel import Field, SQLModel


def _normalize_isbn(value: str) -> str:
    """Check that a value is a valid ISBN-13.

    Args:
        value: The ISBN, which may contain hyphens or whitespace.

    Returns:
        The ISBN as 13 digits.
    """
    isbn = "".join(value.split()).replace("-", "")
    if len(isbn) != 13 or not (isbn.isascii() and isbn.isdigit()):
        msg = "ISBN must have 13 digits"
        raise ValueError(msg)
    if not isbn.startswith(("978", "979")):
        msg = "ISBN must start with 978 or 979"
        raise ValueError(msg)
    weighted_sum = sum(int(digit) * (3 if i % 2 else 1) for i, digit in enumerate(isbn))
    if weighted_sum % 10 != 0:
        msg = "ISBN check digit is wrong"
        raise ValueError(msg)
    return isbn


ISBN = Annotated[
    str,
    AfterValidator(_normalize_isbn),
    PydanticField(title="ISBN", description="An ISBN-13."),
]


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
