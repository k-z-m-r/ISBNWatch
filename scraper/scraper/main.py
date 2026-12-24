"""Scrape prices on a fixed interval, until stopped."""

import asyncio
import logging
import signal
from contextlib import suppress
from datetime import UTC, datetime, timedelta

from scraper.config import settings
from scraper.db import engine
from scraper.health import start_health_server
from scraper.scrape import run
from shared.logging import configure_logging

logger = logging.getLogger(__name__)

# Scrapes are due every interval, counted from this time.
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)

# The longest single wait for a scrape, in seconds. Re-reading the clock after
# each keeps scrapes on time where a long wait drifts from the wall clock, as in
# Docker Desktop's VM.
MAX_WAIT_SECONDS = 60


def next_scrape(now: datetime, interval_minutes: int) -> datetime:
    """Find when the next scrape is due.

    Scrapes are due every `interval_minutes`, counted from 00:00 UTC on
    1 January 1970.

    Args:
        now: The current time.
        interval_minutes: The minutes between scrapes.

    Returns:
        The first scrape time after `now`, in UTC.
    """
    interval = timedelta(minutes=interval_minutes)
    return EPOCH + ((now - EPOCH) // interval + 1) * interval


async def schedule(interval_minutes: int, stop: asyncio.Event) -> None:
    """Wait for each scrape time from `next_scrape`, then scrape, until stopped.

    Nothing is scraped at start: the first run waits for the next scrape time,
    and a missed one is skipped. A failed run is logged, and the next one still
    happens on time. It waits in steps of up to `MAX_WAIT_SECONDS`, re-reading
    the clock after each, so a long wait doesn't drift from the wall clock.

    Args:
        interval_minutes: The minutes between scrapes.
        stop: Ends the schedule once set, without waiting for the next scrape.
    """
    while True:
        now = datetime.now(UTC)
        due = next_scrape(now, interval_minutes)
        wait = (due - now).total_seconds()
        logger.info(
            "Next scrape at %s UTC, in %d minutes", f"{due:%H:%M}", round(wait / 60)
        )

        # Wait in steps until the clock reaches the scrape time.
        while (remaining := (due - datetime.now(UTC)).total_seconds()) > 0:
            with suppress(TimeoutError):
                await asyncio.wait_for(
                    stop.wait(), timeout=min(remaining, MAX_WAIT_SECONDS)
                )
                logger.info("Stopping")
                return

        try:
            await run()
        except Exception:
            logger.exception("Scrape failed")


def main() -> None:
    """Start the health server, then scrape on the configured interval."""
    # 1. Log in the format every service shares.
    configure_logging("scraper", settings.PROJECT_LOG_LEVEL)

    # 2. Run the health server and the scheduler on one event loop, so the
    # health server keeps answering while the scheduler runs.
    stop = asyncio.Event()
    with asyncio.Runner() as runner:
        # 3. Finish the current run, then shut down, on SIGTERM from
        # `docker stop` or SIGINT from watchfiles reloading in dev (or Ctrl+C).
        for stop_signal in (signal.SIGINT, signal.SIGTERM):
            runner.get_loop().add_signal_handler(stop_signal, stop.set)

        # 4. Start answering health checks.
        server = runner.run(start_health_server(settings.SCRAPER_HEALTH_PORT))
        logger.info("Health server listening on port %d", settings.SCRAPER_HEALTH_PORT)

        # 5. Scrape until stopped, then stop answering health checks.
        try:
            runner.run(schedule(settings.SCRAPER_INTERVAL_MINUTES, stop))
        finally:
            server.close()
            runner.run(server.wait_closed())
            runner.run(engine.dispose())


if __name__ == "__main__":
    main()
