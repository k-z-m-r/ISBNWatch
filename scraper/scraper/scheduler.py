"""Scrape prices on a fixed interval, until stopped."""

import asyncio
import logging

from scraper.config import settings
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
    """Scrape prices on the configured interval."""
    logging.basicConfig(level=logging.INFO)
    asyncio.run(schedule(settings.SCRAPER_INTERVAL_MINUTES))


if __name__ == "__main__":
    main()
