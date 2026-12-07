"""Errors raised when scraping book prices."""


class PriceScrapeError(Exception):
    """A price could not be scraped."""


class BookNotFoundError(PriceScrapeError):
    """The store doesn't sell the book."""


class ScraperNotConfiguredError(Exception):
    """A store's scraper is missing the settings it needs."""
