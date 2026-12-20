"""Logging set up the same way in every ISBNWatch service."""

import logging


def configure_logging(service: str, level: str) -> None:
    """Log one line per message to stderr.

    Each line reads `<time> <LEVEL> [<service> <logger>] <message>`, with the
    time's UTC offset.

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
