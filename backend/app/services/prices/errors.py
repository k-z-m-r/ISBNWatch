"""Errors raised when fetching book prices."""


class PriceFetchError(Exception):
    """A price could not be fetched."""


class BookNotFoundError(PriceFetchError):
    """The store doesn't sell the book."""
