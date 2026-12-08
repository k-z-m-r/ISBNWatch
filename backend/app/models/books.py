"""Request and response models for books."""

from sqlmodel import SQLModel

from shared.models.books import BookBase
from shared.models.types import ISBN


class BookCreate(SQLModel):
    """A book's ISBN."""

    isbn: ISBN


class BookPublic(BookBase):
    """A book as returned by the API."""
