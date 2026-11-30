"""Table models.

Every models module is imported here, so importing this package registers all
tables on `SQLModel.metadata`.
"""

from app.api.models.books import Book
from app.api.models.prices import PriceHistory, StoreFront

__all__ = ["Book", "PriceHistory", "StoreFront"]
