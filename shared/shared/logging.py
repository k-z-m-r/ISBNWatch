"""Logging set up the same way in every ISBNWatch service."""

import logging


def configure_logging(service: str, level: str) -> None:
    """Log one line per message to stderr.

    Each line reads `<time> <LEVEL> [<service> <logger>] <message>`, with the
    time's UTC offset. httpx's line for each request is logged at DEBUG, and
    httpcore's trace of each connection not at all.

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

    # Clear httpx's filters first, so calling this again doesn't stack them.
    logging.getLogger("httpx").filters.clear()
    log_as("httpx", "DEBUG")
    logging.getLogger("httpcore").setLevel(logging.WARNING)


def log_as(name: str, level: str) -> None:
    """Log every line from a logger at one level, whatever level it was logged at.

    Args:
        name: The logger's name, such as "httpx".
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
