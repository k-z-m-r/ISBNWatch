"""Logging set up the same way in every ISBNWatch service."""

import logging


def configure_logging(service: str, level: str) -> None:
    """Log one line per message to stderr.

    Each line reads `<time> <LEVEL> [<service> <logger>] <message>`, with the
    time's UTC offset. httpx2's line for each request is logged at DEBUG, and
    httpcore2's trace of each connection not at all.

    Args:
        service: The service's name, such as "backend", shown on every line.
        level: The least severe level to log, such as "INFO".
    """
    logging.basicConfig(
        level=level,
        format=f"%(asctime)s %(levelname)s [{service} %(name)s] %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
        force=True,
    )

    # Clear httpx2's filters first, so calling this again doesn't stack them.
    logging.getLogger("httpx2").filters.clear()
    log_as("httpx2", "DEBUG")
    logging.getLogger("httpcore2").setLevel(logging.WARNING)


def log_as(name: str, level: str) -> None:
    """Log every line from a logger at one level, whatever level it was logged at.

    Args:
        name: The logger's name, such as "httpx2".
        level: The level to log its lines at, such as "DEBUG".
    """
    levelno = logging.getLevelNamesMapping()[level]

    def relabel(record: logging.LogRecord) -> bool:
        record.levelno = levelno
        record.levelname = level
        # The logger checked the line's level before this filter ran, so check
        # the new level too.
        return logging.getLogger().isEnabledFor(levelno)

    logging.getLogger(name).addFilter(relabel)
