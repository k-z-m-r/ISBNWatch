"""Errors raised when scraping book prices."""


class PriceScrapeError(Exception):
    """A price could not be scraped."""


class BookNotFoundError(PriceScrapeError):
    """The store doesn't sell the book."""
