"""Table models.

Every models module is imported here, so importing this package registers all
tables on `SQLModel.metadata`.
"""

from core.models.books import Book
from core.models.interests import PriceInterest
from core.models.prices import PriceHistory

__all__ = ["Book", "PriceHistory", "PriceInterest"]
