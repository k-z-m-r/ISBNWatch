"""Table models.

Every models module is imported here, so importing this package registers all
tables on `SQLModel.metadata`.
"""

from app.models.books import Book
from app.models.interests import PriceInterest
from app.models.prices import PriceHistory

__all__ = ["Book", "PriceHistory", "PriceInterest"]
