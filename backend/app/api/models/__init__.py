"""Table models.

Every models module is imported here, so importing this package registers all
tables on `SQLModel.metadata`.
"""

from app.api.models.books import Book, PriceHistory, PriceInterest
from app.services.prices.storefront import StoreFront

__all__ = ["Book", "PriceHistory", "PriceInterest", "StoreFront"]
