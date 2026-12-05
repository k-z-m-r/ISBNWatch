"""Errors raised when fetching book metadata from Open Library."""


class OpenLibraryError(Exception):
    """A book's metadata could not be fetched from Open Library."""


class RecordNotFoundError(OpenLibraryError):
    """Open Library has no record for the ISBN."""


class IncompleteRecordError(OpenLibraryError):
    """Open Library's record for the ISBN is missing data the book needs."""


class OpenLibraryUnreachableError(OpenLibraryError):
    """Open Library could not be reached, or sent a broken response."""
