# Deployment

Running ISBNWatch's prod stack. The quick start is in the [README](../README.md).

## Settings

Copy `.env.example` to `.env`. `make docker-up-prod` refuses to start while `PROJECT_EMAIL` or `POSTGRES_PASSWORD` still has its `.env.example` value. `PROJECT_URL` must be set too. Every other variable has a default, its `.env.example` value, used when `.env` leaves it out.

Don't use `$` in values: Compose reads it as the start of a variable. Write `$$` for a literal `$`.

| Variable | Required | What it does |
|---|---|---|
| `PROJECT_NAME` | No | The app's name, in the API's title and in its requests to other sites. |
| `PROJECT_EMAIL` | Yes | Who to contact about this deployment's requests to other sites, sent with each one. |
| `PROJECT_URL` | Yes | Where this deployment's code lives, sent with each request to other sites. A fork points it at the fork. |
| `PROJECT_LOG_LEVEL` | No | The least severe log level shown: `DEBUG`, `INFO`, `WARNING` or `ERROR`. |
| `TRAEFIK_DOMAIN` | No | The domain the app answers on, `isbnwatch.localhost` by default. |
| `TRAEFIK_PORT` | No | The host port the app is published on, `443` by default. Change it if 443 is taken, such as to `8443`. |
| `POSTGRES_PASSWORD` | Yes | The database password. |
| `SCRAPER_INTERVAL_MINUTES` | No | Minutes between scrapes, counted from 00:00 UTC. |
| `EBAY_CLIENT_ID`, `EBAY_CLIENT_SECRET` | No | eBay API keys. Without them, eBay isn't scraped. |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_SECURITY`, `EMAILS_FROM_EMAIL`, `EMAILS_TO_EMAIL` | No | The email server, and who emails come from and go to. Without them, no emails are sent. |
| `SMTP_USER`, `SMTP_PASSWORD` | No | The email server's login, if it needs one. |
| `EMAILS_FROM_NAME` | No | The name emails come from, such as `ISBNWatch`. |
| `POSTGRES_DB`, `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER` | No | Where the services find the database. Leave them as they are. |
| `BACKEND_API_STR`, `BACKEND_PORT`, `SCRAPER_HEALTH_PORT`, `FRONTEND_PORT`, `PGWEB_PORT`, `MAILPIT_PORT` | No | The API's path and the ports inside the stack. Leave them as they are. |

## eBay

eBay is scraped through its Browse API, which needs keys from an eBay developer account: create an application, and put its client ID and client secret in `EBAY_CLIENT_ID` and `EBAY_CLIENT_SECRET`. Sandbox keys work too.

eBay allows 5,000 searches a day by default, and each scrape makes two searches per book tracked on eBay, one new and one used. Keep those searches times the scrapes a day under that: each scrape warns when they aren't.

## Email

After each scrape, ISBNWatch emails every price that dropped: a book whose total, price plus shipping, is lower than its last at the same store in the same condition. One email lists them all, with each book's old and new total and its listing. A book's first price is never a drop, and a scrape without drops sends nothing. If the email can't be sent, the scraper logs a warning and keeps the prices.

Emails are sent through any SMTP server, such as your email account's. Set `SMTP_HOST`, `SMTP_PORT`, `SMTP_SECURITY`, `EMAILS_FROM_EMAIL` and `EMAILS_TO_EMAIL` together, or none of them. `SMTP_SECURITY` is `starttls` (usually port 587), `ssl` (usually port 465) or `plain`, unencrypted.

To send from your own account, set `EMAILS_FROM_EMAIL` and `SMTP_USER` to its address, and `SMTP_PASSWORD` to an app password made in its security settings, which needs two-step verification on. Its normal password isn't accepted. Emails go to `EMAILS_TO_EMAIL`, at any provider.

| Provider | `SMTP_HOST` | `SMTP_PORT` | `SMTP_SECURITY` |
|---|---|---|---|
| Gmail | `smtp.gmail.com` | `587` | `starttls` |
| Yahoo | `smtp.mail.yahoo.com` | `465` | `ssl` |
| AOL | `smtp.aol.com` | `465` | `ssl` |

Outlook.com and Hotmail accounts can't send this way: they only accept an OAuth sign-in, not a password.

In dev, Mailpit catches the emails instead: see [`docs/development.md`](development.md#mailpit).

## Certificates

Traefik serves its own self-signed certificate until you give it one. To use a trusted certificate, see [`docs/traefik.md`](traefik.md).

## Admin tools

The admin tools are served over plain HTTP on port 8080 of the host's loopback, so only the machine running the stack can open them:

- The API docs: `http://localhost:8080/docs` and `/redoc`.
- pgweb: `http://localhost:8080/pgweb/`. In prod it only runs on request: `docker compose -f docker-compose.yml --profile tools up -d pgweb`.
- Mailpit's inbox: `http://localhost:8080/mailpit/`. In prod it only runs on request: `docker compose -f docker-compose.yml --profile mail up -d mailpit`.
- Traefik's dashboard: `http://localhost:8080/dashboard/`.

## Backups

`make db-backup-prod` saves the database to `backups/`, named by the time in UTC. `make db-restore-prod FILE=backups/<name>.dump` restores one, stopping the backend and scraper while it does.

To back up every night at 03:00, add a line like this to the crontab of the user who runs the stack:

```cron
0 3 * * * cd /path/to/ISBNWatch && make db-backup-prod
```

## Logs

`docker compose -f docker-compose.yml logs <service>` shows a service's logs, such as `scraper`. Set `PROJECT_LOG_LEVEL=DEBUG` to see every price found and every request made, then run `make docker-restart-prod`.

## Upgrading

1. Get the new release's code, such as with `git pull` on `main`.
2. Run `make docker-up-prod`. A variable the release adds takes its default until you set it in `.env`.

## Upgrading from before 1.0

Once, before the first `make docker-up-prod` on 1.0:

1. Copy the database into the volume 1.0 uses. The old volume is `isbnwatch_db-data` (`docker volume ls` lists it):
   ```bash
   make docker-volumes-prod
   docker run --rm -v isbnwatch_db-data:/from:ro -v isbnwatch-db-data:/to alpine cp -a /from/. /to/
   ```
2. Compare `.env` with `.env.example`: add the variables that are new, and remove the ones that are gone.
3. Record the database as already migrated, since it was made before migrations:
   ```bash
   docker compose -f docker-compose.yml run --rm prestart alembic -c backend/alembic.ini stamp head
   ```
4. Run `make docker-up-prod`, then check the database matches the models:
   ```bash
   docker compose -f docker-compose.yml exec backend make backend-check_migrations
   ```
