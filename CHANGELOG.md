# Changelog

All notable changes to ISBNWatch are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.3.1] - 2026-12-30

### Fixed

- A `.env` without a variable no longer breaks the stack: in the Compose files, every variable but the three required ones below has its `.env.example` value as a default. A `.env` from before 1.3.0, without `MAILPIT_PORT`, left Traefik with no routes, so every page was a 404.
- React no longer warns about next-themes' script, in the browser or in the tests.

### Changed

- `PROJECT_EMAIL`, `PROJECT_URL` and `POSTGRES_PASSWORD` are required: Compose refuses to start without them.
- The frontend loads each page's code when it's opened, so the first load is a third smaller, and the Prices tab's chart library only loads with that tab.
- The frontend builds with `@vitejs/plugin-react` in place of `@vitejs/plugin-react-swc`, so it no longer installs SWC.
- `docs/deployment.md` says how to upgrade to any release, and the docs list Mailpit with the other admin tools.

## [1.3.0] - 2026-12-28

### Added

- Price drop emails: after each scrape, one email lists every price whose total, price plus shipping, is lower than its last at the same store in the same condition, with the old and new totals and the listing. Emails go through any SMTP server, set up with the `SMTP_` and `EMAILS_` settings in `.env`, and are off without them.
- Mailpit, in the `mail` profile, which the dev stack starts: it catches the dev stack's emails, shown at `/mailpit` on the admin port.
- Search the books list by title, author and ISBN, under "Search Options" above it. A search matches a whole field, ignoring case, with `*` as a wildcard, and an ISBN ignores hyphens and spaces. The search is kept in the URL.
- `title`, `author` and `isbn` parameters on `GET /books/`, which search the same way.

### Changed

- Hiding a store's line on the Prices chart fits the y-axis to the lines still shown.
- A field's description is in a hint beside its label, opened by clicking or tapping its icon, instead of under the input.
- The frontend tests run in the dev stack's frontend container, like the backend's and scraper's, locally and in CI.
- `make frontend-lint` applies Biome's safe fixes and sorts imports, and prek runs it on commit.
- pgweb has a healthcheck.
- uv and npm lock only releases at least 7 days old, with `exclude-newer` in the root `pyproject.toml` and `min-release-age` in `frontend/.npmrc`, and uv itself is pinned to 0.14 for local runs and CI.
- The frontend has a version, ISBNWatch's, which `make project-versions` checks with the others.
- `docs/dependencies.md` says how to bump every package within its range at once, and to keep a raised range only if its checks pass.
- Versions bumped: fastapi 0.168.4, Starlette 1.11, Uvicorn 0.58, SQLAlchemy 2.1.10, prek 0.6.2, Vite 8.4.5 and `@hey-api/openapi-ts` 0.99, with the API client regenerated. httpx2 goes back to 2.18.1 and TanStack Table to 9.3.4, the newest releases at least 7 days old.

## [1.2.0] - 2026-12-26

### Added

- Prices have a condition, New or Used. A book tracked at a store is priced in every condition the store sells: Barnes and Noble new only, eBay new and used.
- eBay's used price is the cheapest copy in the best used condition listed, Like New, then Very Good, Good and Acceptable.
- The Prices tab has a line per store and condition, such as "eBay (Used)", with used lines dashed in the store's color, and a Condition column in its table.
- `GET /prices/` groups prices by store front and condition.

### Changed

- Prices saved before 1.2.0 are New.
- Each eBay interest takes two eBay searches a scrape, one per condition, and the daily search limit warning counts them that way.

## [1.1.1] - 2026-12-25

### Added

- `docs/dependencies.md` says how to bump each kind of pin by hand, Python and frontend packages, images, GitHub Actions and prek hooks, taking releases at least 7 days old.

### Changed

- The first versions bumped by hand: fastapi 0.168.3, ruff 0.17.8, ty 1.5, uvloop 0.24, TanStack Query 5.108.9, jsdom 31.3, Vite 8.4.4, and the Python 3.14.11 and nginx 1.31.11 images.

### Removed

- Dependabot. Its updates rewrote `~=` pins as ranges, so every pin is now bumped by hand.

## [1.1.0] - 2026-12-25

### Added

- Sort the books list by clicking its column headers: each click adds a column to the sort, then flips it, then takes it out, so several columns can sort at once. The page, the rows per page (`limit`) and the sort are kept in the URL.
- A `sort` parameter on `GET /books/` and `GET /interests/`: column names as repeated keys, each with `-` in front to sort it descending, such as `sort=-title&sort=author`. An unknown column is a 422.
- A light and dark mode switch in the header, remembered across reloads and tabs.
- Page titles on every page, the not-found and error pages included.
- Memory limits on every service, and CPU limits on the backend and scraper, in `docker-compose.yml`. Dev and CI give the backend, scraper and frontend more memory.
- `make project-versions`, which checks that versions written in several places agree: ISBNWatch's own, Node's, Python's, uv's, and each GitHub Action's pin.
- `make docker-check`, which checks the Compose files of every stack with `docker compose config`.

### Changed

- `GET /books/` and `GET /interests/` have no order of their own any more: without `sort`, rows come in the database's order.
- The books list is ordered by author, then title.
- The Prices chart's store colors stay apart for colorblind readers, and its legend is above the chart, larger, and hides or shows each store's line on its own.
- Table columns keep even widths, and text too long for its cell is cut off with "…", shown in full on hover.
- The backend and scraper use httpx2, httpx's maintained continuation, in place of httpx.
- The backend uses uvloop and httptools again, except on Windows.
- Node's version is read from `.node-version`, and the packages build with `uv_build` 0.14, the uv images' version.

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

[Unreleased]: https://github.com/k-z-m-r/ISBNWatch/compare/v1.3.1...HEAD
[1.3.1]: https://github.com/k-z-m-r/ISBNWatch/compare/v1.3.0...v1.3.1
[1.3.0]: https://github.com/k-z-m-r/ISBNWatch/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/k-z-m-r/ISBNWatch/compare/v1.1.1...v1.2.0
[1.1.1]: https://github.com/k-z-m-r/ISBNWatch/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/k-z-m-r/ISBNWatch/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/k-z-m-r/ISBNWatch/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/k-z-m-r/ISBNWatch/releases/tag/v1.0.0
