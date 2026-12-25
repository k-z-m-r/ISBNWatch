# Logging

Every Python service logs one line per message to stderr, as `<time> <LEVEL> [<service> <logger>] <message>`, through `configure_logging` in `shared/shared/logging.py`. Each entry point calls it first, with its service's name and `PROJECT_LOG_LEVEL`. Never call `logging.basicConfig` or `logging.config.fileConfig` anywhere else.

- In each module that logs, put `logger = logging.getLogger(__name__)` after the imports, so every line names the module it came from.
- Pass values as arguments, as in `logger.info("Deleted %s", isbn)`, not with an f-string.
- Put the context in the message, such as the ISBN and store front, so the line makes sense on its own.
- Use the level that fits:
  - `DEBUG` for detail while investigating, such as each price the scraper finds.
  - `INFO` for what the app did, once per event or run, such as a book added or a run's summary.
  - `WARNING` when something failed or is misconfigured but the app carried on, such as a scrape the next run retries.
  - `ERROR` for a failure someone should look at, with `logger.exception` when there's a traceback.
- Don't log people's own mistakes, such as a 404 or 422: the response already says what was wrong.
- Never log secrets, such as `POSTGRES_PASSWORD`, the eBay keys or tokens, or `POSTGRES_URI`, which holds the password.

Set `PROJECT_LOG_LEVEL=DEBUG` in `.env` to see everything.

## Third-party loggers

Libraries log through the same format and `PROJECT_LOG_LEVEL`. When a library logs at a level that doesn't fit the list above, such as a line per request at `INFO`, relabel its lines with `log_as(name, level)` from `shared/shared/logging.py`. It checks the new level against `PROJECT_LOG_LEVEL`, not against a level set on the library's logger.

Set up a library used by both services in `configure_logging`, and a library one service uses in that service's entry point:

- httpx2, in `configure_logging`: each request's line at `DEBUG`. httpcore2, which traces every connection, is off.
- uvicorn, in `backend/app/main.py`: its loggers' own handlers are cleared, so their lines use the shared format. Its access log is at `DEBUG`, since Traefik's access log already records every request.
- Alembic sets up no logging: `backend/app/alembic/env.py` has no `fileConfig`, and `backend/alembic.ini` has no logging sections. During prestart, its lines use prestart's setup. Run from the migration targets, it only prints warnings and errors, and the revision file shows what autogenerate detected.
