"""Scrape prices on a fixed interval, until stopped."""

import asyncio
import logging

from scraper.config import settings
from scraper.health import start_health_server
from scraper.scrape import run

logger = logging.getLogger(__name__)


async def schedule(interval_minutes: int) -> None:
    """Scrape prices, then wait the interval before the next run.

    A failed run is logged, and the next one still happens on time.

    Args:
        interval_minutes: The minutes to wait after each run.
    """
    while True:
        try:
            await run()
        except Exception:
            logger.exception("Scrape failed")
        logger.info("Next scrape in %d minutes", interval_minutes)
        await asyncio.sleep(interval_minutes * 60)


def main() -> None:
    """Start the health server, then scrape on the configured interval."""
    logging.basicConfig(level=logging.INFO)

    # One event loop for both, so the health server keeps answering while the
    # scheduler runs.
    with asyncio.Runner() as runner:
        # Start answering health checks.
        server = runner.run(start_health_server(settings.SCRAPER_HEALTH_PORT))
        logger.info("Health server listening on port %d", settings.SCRAPER_HEALTH_PORT)

        # Scrape until stopped, then stop answering health checks.
        try:
            runner.run(schedule(settings.SCRAPER_INTERVAL_MINUTES))
        finally:
            server.close()
            runner.run(server.wait_closed())


if __name__ == "__main__":
    main()
