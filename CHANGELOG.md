# Changelog

All notable changes to ISBNWatch are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.1] - 2026-12-23

### Fixed

- Dependabot now opens pull requests for the Python dependencies. It raises each `~=` pin to the new version.

### Changed

- The backend and scraper declare their dependencies without extras, which Dependabot can't read: `fastapi`, `fastapi-cli` and `httpx` instead of `fastapi[standard]`, `psycopg` and `psycopg-binary` instead of `psycopg[binary]`, and `sqlmodel` and `greenlet` instead of `sqlmodel[asyncio]`. The backend's tests add `httpx2`, which Starlette's test client uses. The backend no longer installs the rest of `fastapi[standard]`, which it didn't use.

## [1.0.0] - 2026-12-23

### Added

- Add books by ISBN-10 or ISBN-13, with their title, author and cover from Open Library.
- Track each book's price at Barnes and Noble and eBay, from its Tracking tab.
- A scraper that checks every tracked book on a fixed schedule, every `SCRAPER_INTERVAL_MINUTES` from 00:00 UTC.
- A Prices tab per book, charting every store's price over a range of days and listing each store's latest price with a link to its listing.
- A prod stack, started with `make docker-up-prod`, which refuses to start while `PROJECT_EMAIL` or `POSTGRES_PASSWORD` still has its placeholder.
- Traefik as the only way in: the app over HTTPS on `TRAEFIK_DOMAIN` and `TRAEFIK_PORT`, with a rate limit, and the admin tools (API docs, pgweb, Traefik's dashboard) on port 8080 of the host's loopback only.
- `make traefik-generate_cert`, to make a locally trusted certificate with mkcert.
- Database migrations with Alembic, run by prestart before the backend starts.
- `make db-backup-prod` and `make db-restore-prod`, to back up and restore the database.
- One log format for every service, at `PROJECT_LOG_LEVEL`.
- Healthchecks for every long-running service, and log rotation.
- A README, `docs/` and a README per package.

### Changed

- The prod database's volume is now `isbnwatch-db-data`, and `.env` has new variables (`TRAEFIK_DOMAIN`, `TRAEFIK_PORT`, `PROJECT_URL`, `PROJECT_LOG_LEVEL`). Databases from before 1.0 need upgrading once: see [`docs/deployment.md`](docs/deployment.md#upgrading-from-before-10).

### Removed

- `FRONTEND_HOST` and `FRONTEND_API_URL`: the app and its API share one origin behind Traefik.

[Unreleased]: https://github.com/k-z-m-r/ISBNWatch/compare/v1.0.1...HEAD
[1.0.1]: https://github.com/k-z-m-r/ISBNWatch/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/k-z-m-r/ISBNWatch/releases/tag/v1.0.0
