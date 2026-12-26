# Scraper

`isbnwatch-scraper` holds the scrapers and the scheduler that runs them.

## Checks and tests

With the dev stack up, run its tests with `make scraper-test` in the scraper container. They follow [`docs/testing.md`](../docs/testing.md), and call the live stores.

Tests that use the database or make requests are async, and marked `@pytest.mark.anyio`. Use the `unconfigured` fixture for settings with every optional store unconfigured.

## Scrapers

Each store front has a scraper in `scraper/scraper/scrapers/`. To add one:

- Add the store to `StoreFront` in `shared/shared/models/types.py`, in alphabetical order, and the conditions it sells to `StoreFront.eligible_conditions`.
- Subclass `PriceScraper` and implement the async `scrape` method, which takes a `Condition`, one of the store's eligible conditions, and an `httpx2.AsyncClient`, and returns a `ScrapedPrice`: the price and shipping cost in cents, with shipping `0` when it's free or not available. Raise `BookNotFoundError` when the store doesn't sell the book in that condition, and `PriceScrapeError` when the price can't be scraped.
- If the scraper needs settings, such as API keys, add them to `scraper/scraper/config.py` as an optional section (see [`docs/environment.md`](../docs/environment.md)) and override `from_settings` to raise `ScraperNotConfiguredError` when they are missing. The scrape job skips store fronts without their settings.
- Register the scraper in `_REGISTRY` in `scraper/scraper/scrapers/registry.py`.
- Regenerate the API client with `make frontend-generate_client` in the frontend dev container, so the frontend knows the new store front, and give it a line color in `STORE_FRONT_COLORS` in `frontend/src/routes/_layout/books/$isbn/prices.tsx`.

The scraper service scrapes every active interest, in each of its store front's eligible conditions, every `SCRAPER_INTERVAL_MINUTES`, counted from 00:00 UTC, up to four requests at a time per store front. It waits for the next scrape time when it starts, so a scrape time missed while it was down is skipped. To scrape now, run `make scraper-scrape` in the scraper container, in dev or prod.
