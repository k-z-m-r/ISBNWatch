# ISBNWatch

A self-hosted book price tracker. Add books by ISBN, choose the stores to watch (Barnes and Noble and eBay), and ISBNWatch checks their prices on a schedule and charts each store's price over time.

## How it fits together

- **Traefik** is the only way in: it serves the app over HTTPS, and the admin tools on the host only.
- **frontend** serves the web app.
- **backend** is the API the app calls.
- **scraper** checks every tracked book's prices on a schedule.
- **db** is Postgres, and **prestart** migrates it before the backend starts.
- **pgweb**, a read-only database browser, runs in dev, and in prod on request.
- **Mailpit** catches the scraper's emails, in dev, and in prod on request.

## Prerequisites

- Docker, with Compose.
- `make`.
- On Windows, WSL. Clone the repository inside WSL's file system, not under `/mnt/c`: Docker reads Windows folders slowly, and now and then fails with `EIO` errors.

## Quick start

1. Clone the repository, and copy `.env.example` to `.env`.
2. In `.env`, change `PROJECT_EMAIL` to your email and `POSTGRES_PASSWORD` to a password of your own. `make docker-up-prod` refuses to start until you do.
3. Run `make docker-up-prod`.
4. Open `https://isbnwatch.localhost/`. Type the `https://`: only HTTPS is served. The browser warns about the certificate until you accept it or set up a trusted one (see [`docs/traefik.md`](docs/traefik.md)).

For development, run `make docker-up-dev` instead (see [`docs/development.md`](docs/development.md)).

## Docs

| Topic | Where |
|---|---|
| Running prod: settings, eBay keys, email, admin tools, backups, logs, upgrading | [`docs/deployment.md`](docs/deployment.md) |
| The workspace, Make targets, dev containers | [`docs/development.md`](docs/development.md) |
| Pinning and updating dependencies | [`docs/dependencies.md`](docs/dependencies.md) |
| Environment variables, `.env`, ports | [`docs/environment.md`](docs/environment.md) |
| Docker Compose conventions, the CI stacks | [`docs/docker-compose.md`](docs/docker-compose.md) |
| Traefik, routing, certificates | [`docs/traefik.md`](docs/traefik.md) |
| Logging | [`docs/logging.md`](docs/logging.md) |
| Models | [`docs/models.md`](docs/models.md) |
| Writing tests | [`docs/testing.md`](docs/testing.md) |
| The API, migrations | [`backend/README.md`](backend/README.md) |
| What the services share | [`shared/README.md`](shared/README.md) |
| Scrapers, adding a store | [`scraper/README.md`](scraper/README.md) |
| The frontend | [`frontend/README.md`](frontend/README.md) |
