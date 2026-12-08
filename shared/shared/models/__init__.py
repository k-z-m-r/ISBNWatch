"""Table models.

Every models module is imported here, so importing this package registers all
tables on `SQLModel.metadata`.
"""

from shared.models.books import Book
from shared.models.interests import PriceInterest
from shared.models.prices import PriceHistory

__all__ = ["Book", "PriceHistory", "PriceInterest"]
