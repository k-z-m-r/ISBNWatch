# Contributing to ISBNWatch

Thanks for your interest in contributing! This guide covers the conventions the project follows.

## Spell checking

The repository is spell checked with [Typos](https://github.com/crate-ci/typos). It only flags known misspellings, not words it doesn't recognize, so names and jargon need no special handling.

Run it with `make project-typos`. It also runs as a prek hook, so `make project-prek` and every commit check spelling. It reports typos but never fixes them.

If Typos flags a word that is spelled that way on purpose, allow it in `[tool.typos.default.extend-words]` in the root `pyproject.toml` by mapping the word to itself, as in `word = "word"`.

## Dependencies

Pin dependencies in `pyproject.toml` with the compatible release operator (`~=`) and a full version, for example `ruff~=0.17.2`. This allows patch updates (`>=0.17.2, <0.18`) while blocking upgrades that may break things.

The exception is `requires-python`, which stays a lower bound (`>=`). The exact interpreter version is set in `.python-version`.

Dependency groups, such as `dev`, are opt-in: every `pyproject.toml` sets `default-groups = []`, so uv installs none unless a command asks for one. Make targets that need dev tools, such as the tests, linters and type checks, pass `--group dev`. Targets that also run in prod containers, such as `scraper-scrape`, call Python directly instead of `uv run`: prod containers run as a user uv can't write a cache for, and the image's virtual environment is already on `PATH`. The Dockerfiles' dev stages sync with `--group dev`, and their prod stages without it.

### Updates

Dependabot, configured in `.github/dependabot.yml`, checks every pin each week: the Python packages (uv), the frontend's packages (npm), the images in the Dockerfiles and Compose files, the GitHub Actions and the prek hooks. It opens one grouped PR per ecosystem against `dev`, only for releases at least 7 days old. Review it like any other PR.

It skips what has to be updated by hand:

- `@hey-api/openapi-ts`, since a new version changes the generated client. Bump it in `frontend/package.json`, run `make frontend-generate_client` in the frontend dev container, and commit both.
- Postgres major versions, since the database files don't carry over to a new major version. Back up with `make db-backup-prod`, start the new version on an empty volume, and restore with `make db-restore-prod FILE=…`.
- Python and uv minor versions, and every Node version, since each is pinned in more than one place. Update all of a version's pins in one PR:
  - Python: the `python` image in `backend/Dockerfile` and `scraper/Dockerfile`, and `.python-version`.
  - uv: the `ghcr.io/astral-sh/uv` image in `backend/Dockerfile` and `scraper/Dockerfile`, and `uv_build` in the three packages' `pyproject.toml`.
  - Node: the `node` image in `frontend/Dockerfile`, and `node-version` in `.github/workflows/static.yml` and `.github/workflows/tests.yml`.

  Dependabot still updates Python and uv patch versions, which none of the other pins need.

## Packages

The repository is a uv workspace with three Python packages:

- `shared/` (`isbnwatch-shared`) holds what the services share: the table models, in `shared/shared/models/`, and `DatabaseSettings`, in `shared/shared/config.py`.
- `backend/` (`isbnwatch-backend`) holds the API, its request and response models, and the prestart job. It depends on `shared`.
- `scraper/` (`isbnwatch-scraper`) holds the scrapers and the scheduler that runs them. It depends on `shared`.

Each package has its own tests and its own pytest and coverage settings in its `pyproject.toml`. Run them from the host with `make shared-test`, and, with the dev stack up, `make backend-test` and `make scraper-test` in the backend and scraper containers.

## Makefile targets

The Makefile is the one place project commands live. Any command run more than once gets a target, and CI and these docs call the target instead of repeating the command. Run `make help` to list them.

Name targets `<service>-<action>`, adding `-<deployment>` only when the target acts on a whole stack or on prod:

- `<service>-<action>` runs where you call it. For example, `python-lint` and `shared-test` run on the host, and `backend-test` runs inside the backend container. Container targets refuse to run outside a container: open the service's dev container, or run `docker compose -f docker-compose.yml -f docker-compose.dev.yml exec <service> bash`, then run the target there. CI does the same with `exec -T <service> make <target>`.
- `<service>-<action>-<deployment>` acts on that stack from the host. For example, `docker-up-prod` starts the prod stack.

Each package has its own `-check`, `-format` and `-lint` targets, such as `backend-lint`. The `python-` targets run them for every package.

Targets that only other targets use, such as the `_project-check_container` check, start with an underscore and have no `## ` help comment, so `make help` doesn't list them.

Dockerfile `CMD`s, Compose `command:`s and healthchecks stay as they are: they define how containers run, not commands people type.

## Dev containers

There is a dev container for each service, in `.devcontainer/backend/`, `.devcontainer/frontend/` and `.devcontainer/scraper/`. Open the one for the package you're working on; VS Code asks which when you reopen the repository in a container.

Each container has only its own package's dependencies, plus `shared`. Imports from the other service show as unresolved there, which is expected: work on that code in its own container.

## Docstrings

Write docstrings in [Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings), without types. The type hints already give them.

- Always omit `Raises:` sections.
- Omit `Returns:` when the function returns `None`.

```python
def health_check() -> bool:
    """Report that the service is up.

    Returns:
        Always True.
    """
```

## Logging

Every Python service logs one line per message to stderr, as `<time> <LEVEL> [<service> <logger>] <message>`, through `configure_logging` in `shared/shared/logging.py`. Each entry point calls it first, with its service's name and `PROJECT_LOG_LEVEL`: `backend/app/main.py`, `backend/app/jobs/prestart.py`, `scraper/scraper/main.py` and `scraper/scraper/scrape.py`. Never call `logging.basicConfig` or `logging.config.fileConfig` anywhere else.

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

### Third-party loggers

Libraries log through the same format and `PROJECT_LOG_LEVEL`. When a library logs at a level that doesn't fit the list above, such as a line per request at `INFO`, relabel its lines with `log_as(name, level)` from `shared/shared/logging.py`. It checks the new level against `PROJECT_LOG_LEVEL`, not against a level set on the library's logger.

Set up a library used by both services in `configure_logging`, and a library one service uses in that service's entry point:

- httpx, in `configure_logging`: each request's line at `DEBUG`. httpcore, which traces every connection, is off.
- uvicorn, in `backend/app/main.py`: its loggers' own handlers are cleared, so their lines use the shared format. Its access log is at `DEBUG`, since Traefik's access log already records every request.
- Alembic sets up no logging: `backend/app/alembic/env.py` has no `fileConfig`, and `backend/alembic.ini` has no logging sections. During prestart, its lines use prestart's setup. Run from the migration targets, it only prints warnings and errors, and the revision file shows what autogenerate detected.

## Models

Name model fields in camelCase, for example `imageUrl` and `priceCents`.

Declare every field with `Field`, giving it a `title` and a `description`. These appear in the OpenAPI schema.

Type ISBNs a user sends with `ISBN`, which accepts an ISBN-10 or ISBN-13. Type stored and returned ISBNs with `ISBN13`. Both always hold the ISBN-13.

```python
title: str = Field(
    title="Title",
    description="The book's title.",
)
```

Table models and the base models they build on go in `shared/shared/models/`. Models only the API uses, such as `BookCreate` and `BookPublic`, go in `backend/app/models/`.

When you add a models module under `shared/shared/models/`, import its models in `shared/shared/models/__init__.py`. That is what registers their tables.

### Migrations

The database schema is managed with [Alembic](https://alembic.sqlalchemy.org/), in `backend/app/alembic/`. The prestart job migrates the database to the latest revision whenever the stack starts.

Every change to a table model needs a migration, committed with the change. With the dev stack up, generate it with `make backend-generate_migration MESSAGE="what changed"` in the backend container, then read it through: autogenerate can miss or misstate things. For example, it writes `storeFront` columns as `sa.Enum(...)`, but they are stored as `sa.String(length=255)`. Revision files are named by date and message, such as `2026-12-17_initial_schema.py`. CI fails when the migrations don't match the models.

AI assistants must not generate revisions. A person runs `backend-generate_migration` and reviews what it writes. An assistant may only edit a net-new revision, one added on the current branch and not yet on `main`, for example to fix something autogenerate got wrong. Revisions already on `main` are never edited, by anyone.

## Scrapers

Each store front has a scraper in `scraper/scraper/scrapers/`. To add one:

- Add the store to `StoreFront` in `shared/shared/models/types.py`.
- Subclass `PriceScraper` and implement the async `scrape` method, which takes an `httpx.AsyncClient` and returns a `ScrapedPrice`: the price and shipping cost in cents, with shipping `0` when it's free or not available. Raise `BookNotFoundError` when the store doesn't sell the book, and `PriceScrapeError` when the price can't be scraped.
- If the scraper needs settings, such as API keys, add them to `scraper/scraper/config.py` as an optional section (see below) and override `from_settings` to raise `ScraperNotConfiguredError` when they are missing. The scrape job skips store fronts without their settings.
- Register the scraper in `_REGISTRY` in `scraper/scraper/scrapers/registry.py`.

The scraper service scrapes every active interest every `SCRAPER_INTERVAL_MINUTES`, counted from 00:00 UTC, up to four requests at a time per store front. It waits for the next scrape time when it starts, so a scrape time missed while it was down is skipped. To scrape now, run `make scraper-scrape` in the scraper container, in dev or prod.

## Frontend

### API client

The API client in `frontend/src/client/` is generated from the backend's OpenAPI schema. After changing the backend's models or routes, run `make frontend-generate_client` in the frontend dev container, with the dev stack up, and commit the result. Never edit `frontend/src/client/` by hand.

Call the API only through the generated code: get data with the generated query options, such as `booksReadBookOptions`, send changes with the generated mutation options, such as `booksDeleteBookMutation()`, and refresh cached data with the generated query keys, such as `booksReadBooksQueryKey()`. Never write a query key by hand. A change that takes several calls, such as saving a book's tracking, is one `useMutation` whose `mutationFn` awaits the generated services in turn.

Queries reuse data loaded in the last 30 seconds instead of loading it again, so a change must refresh what it changes with `invalidateQueries`. A change that deletes an item also removes its query with `removeQueries`, once its page is gone, so the item's address shows the not-found page: see the book's Delete button.

### Fields and forms

Build inputs and read-only values from the generated schemas, such as `BookCreateSchema`, instead of writing them by hand. The components in `frontend/src/components/Fields/` take each field's label and description from the schema:

- `SchemaForm` renders a field per property of a request schema and sends the values with generated mutation options, such as `booksCreateBookMutation()`. A 422's errors show under their fields.
- `SchemaField` renders one property as an input.
- `SchemaValue` renders one property's value with its label.
- `SchemaDataList` renders an item's values as a `SchemaValue` per chosen property of an item schema.
- `SchemaTable` renders a paginated table of a list call's results, with a column per chosen property of an item schema. It takes the list call's generated query options and keeps its page in the URL, so give its route `validateSearch: validatePageSearch`.

Use `SchemaTable` to show a list, `SchemaDataList` to show one item and `SchemaForm` to create one.

### Feedback

The query client from `createQueryClient()` in `frontend/src/lib/queryClient.ts` reports every change, so components don't call `toaster` for it:

- A failed change is toasted with the API's reason. A failed load isn't: `QueryResult` shows it where the content would be. Loads retry only failures that may pass next time, never a 4xx.
- A 422 is never toasted: its errors belong under a form's fields.
- A change that succeeds toasts its `meta.success`, such as `useMutation({ ...booksDeleteBookMutation(), meta: { success: "Book deleted" } })`. Leave it out for a change that needs no message.

The router handles the rest. An error while rendering shows the root route's error page, and an address with no page, or an item the API doesn't have (see Routes), shows its not-found page. A page whose loader takes longer than a second shows a spinner, and hovering a link starts loading its page.

### Styling

Set colors, sizes and variants once, in the theme in `frontend/src/theme.ts`, not with style props. Use style props only for what the theme can't know, such as a component's layout (`gap`, `maxW`) or a state of it (`_currentPage`). Colors that identify data, such as each store's line on a chart, are the exception: define them in the file that draws them. So is `colorPalette="red"` on buttons that destroy data, such as Delete.

### Functions and components

Make a function or component only when it's used in more than one place, or when it's a route's component. Otherwise, write the code where it's used.

### Routes

Lay out each route file in `frontend/src/routes/` the same way, in this order:

1. A `/** @file ... */` comment.
2. The imports.
3. The route, `export const Route = createFileRoute(...)({ component: ... })`, under ``/** The route for `<path>`. */``. A route that only redirects, such as `_layout/index.tsx`, has no component and ends here.
4. The route's component, a documented function declaration named in PascalCase after the file's path, leaving out the `_layout/` folder and writing a `$parameter` folder as its name: `Root` for `__root.tsx`, `Layout` for `_layout.tsx`, `BooksRoute` for `_layout/books/route.tsx`, `BooksIndex` for `_layout/books/index.tsx`, `BooksNew` for `_layout/books/new.tsx`, `BooksIsbnRoute` for `_layout/books/$isbn/route.tsx`, `BooksIsbnIndex` for `_layout/books/$isbn/index.tsx`, `BooksIsbnPrices` for `_layout/books/$isbn/prices.tsx` and `BooksIsbnTracking` for `_layout/books/$isbn/tracking.tsx`. Export it only when another route renders it.

Give a layout route's pages tabs with `RouteTabs`, from `frontend/src/components/Common/`, linking each tab to its page's path.

The root route, in `__root.tsx`, renders the toasts below every page, and its `errorComponent` and `notFoundComponent` are the app's error and not-found pages. It gives every route's `loader` the query client, as `context.queryClient`.

A route whose address names an item, such as `/books/$isbn`, loads the item in its `loader` with `queryClient.query({ ...options, staleTime: "static" })`, and throws `notFound()` when the API answers 404 (no such item) or 422 (not a valid name for one). Other failures are left to the page, which shows them as failed loads. Its pages use the same query options, so they reuse what the loader loaded.

### Imports

Import from `frontend/src/` with the `@/` alias, such as `@/client/types.gen` or `@/components/Common/QueryResult`, instead of climbing folders with `../`. Relative imports that don't climb, such as `./schema` or `./client/client.gen`, stay relative. Tests import `tests/fixtures.tsx` by its relative path.

### Doc comments

Start each file with a `/** @file ... */` comment saying what it holds. Put a `/** ... */` comment above each function, type, top-level variable and prop.

### Tests

Give each component its own test file under `frontend/tests/`, at the same path as the component under `frontend/src/`, for example `tests/components/Fields/SchemaForm.test.tsx`. Test against dummy schemas, service calls, and query and mutation options, not the generated ones, so backend changes don't break the tests.

Use the helpers in `frontend/tests/fixtures.tsx`: `renderWithProviders` to render a component, `renderAt` to render the app at a route, `mockService` to make a generated service call answer, and `apiError` for an error like the API's. Both render helpers include the toasts, cleared before each render, so find a toast by its text. `renderAt` gives the router its query client, so loaders run as in the app: mock the calls a route's loader makes for every test of its pages, as the book's tabs do with `readBook` in a `beforeEach`. Vitest unmounts what each test rendered and restores its mocks, so don't write `afterEach` hooks for either.

Write the fewest tests that reach full coverage, each checking one thing.

## Docker Compose

Give every service's keys in the same order, leaving out the ones it doesn't use: `image` or `build`, `restart`, `init`, `ports`, `environment`, `volumes`, `depends_on`, `command`, `logging`, `healthcheck`, `profiles`. That reads as what runs, how it runs, what it's given, what it waits for, what it does, how it's watched, and when it's started. A merge that supplies one of these keys, such as `<<: *after-prestart` for `depends_on`, goes where that key would. In `docker-compose.dev.yml`, the shared merges such as `<<: *dev` come first.

CI runs the dev stack with `docker-compose.ci.yml` on top, through `make docker-up-ci` and `make docker-down-ci`. CI reaches the services with `docker compose exec`, so the file turns off Traefik (its port isn't always free on GitHub's runners) and pgweb, publishes no ports, and stops polling for file changes, which only Windows needs. Put any other change CI needs there.

CI also checks the prod stack, in `.github/workflows/prod.yml`, on every PR into `dev` or `main`: it builds it and starts it with `make docker-up-prod`, on port 8443 with throwaway values for the placeholders, and fails if a service doesn't get healthy. It doesn't test what the stack does.

## Traefik

Traefik is the stack's only way in, in dev and prod alike: it publishes `TRAEFIK_PORT` and routes each request by path, so the app and its API (`/api/v1`) share one origin, `https://<TRAEFIK_DOMAIN>:<TRAEFIK_PORT>/`. Traefik only answers for `TRAEFIK_DOMAIN`. Both are set in `.env`, `isbnwatch.localhost` and `443` by default, so the app is at `https://isbnwatch.localhost/` and leaves `localhost` free for anything else on the machine. Browsers send every `*.localhost` name to the machine itself. If something else already uses 443, set `TRAEFIK_PORT` to a free port, such as `8443`. Apart from the dev stack's database, no other service publishes a port, and the backend needs no CORS.

The admin tools are on a second port, 8080, published on the host's loopback only, so only the machine running the stack can open them, in dev and prod: the API docs (`http://isbnwatch.localhost:8080/docs`, `/redoc`), pgweb (`/pgweb/`) and Traefik's dashboard (`/dashboard/`). Every router in `traefik/dynamic.yml` names its entrypoint: `websecure` for the app, `traefik` for an admin tool.

Its routes, rate limit and certificate are in `traefik/dynamic.yml`. Traefik reads it as a Go template, filling in `{{ env "..." }}` values from the variables the `traefik` service gets in `docker-compose.yml`. To make a new service reachable, add a router and a service there, and add any variable they read to the `traefik` service's `environment:`.

### Certificates

Traefik serves `traefik/certs/cert.pem` (the full chain) and `traefik/certs/key.pem`. Git ignores the folder.

- With no certificate there, Traefik serves its own self-signed one. Everything works, but the browser warns until you accept it.
- `make traefik-generate_cert` creates a certificate for `TRAEFIK_DOMAIN`, `localhost`, `127.0.0.1` and `::1` with mkcert, and makes this machine trust it. Install mkcert first: with Chocolatey or Scoop on Windows (run it as Administrator if Windows refuses permission), with Homebrew on macOS (plus `nss` if you use Firefox), or on Linux after installing `certutil` (`libnss3-tools` on Debian and Ubuntu). Run the target on the machine whose browser you use: from WSL, it trusts the certificate in WSL, not in Windows. mkcert can't add it to Firefox on Windows.
- A public deployment puts its own certificate and key there, from any source.

Restart Traefik after changing the certificate. Never share mkcert's root key, in the folder `mkcert -CAROOT` prints: anyone with it can issue certificates your machine trusts.

## Environment variables

Settings are read from a `.env` file at the repository root. `ProjectSettings` and `DatabaseSettings` in `shared/shared/config.py` hold the settings every service needs, and each service's `Settings` inherits both and adds its own sections:

- `backend/app/core/config.py` for the backend.
- `scraper/scraper/config.py` for the scraper.

### `.env` and `.env.example`

- `.env` holds your local values and is ignored by git. Never commit it.
- `.env.example` is committed and lists every variable with a safe default or placeholder. Never put real secrets in it.
- To get started, copy `.env.example` to `.env` and fill in your values.
- `make docker-up-prod` refuses to start while a critical placeholder, such as `POSTGRES_PASSWORD`, still has its `.env.example` value in `.env`. When you add a placeholder that prod mustn't run with, add its name to `CRITICAL_PLACEHOLDERS` in the `Makefile`.
- When you add, rename or remove a variable, update `.env.example`, the `config.py` that reads it, and the `environment:` of each service that reads it in `docker-compose.yml`, in the same pull request. Project and Postgres variables go in the `x-project-env` and `x-database-env` anchors.

Each service gets only the variables it reads, never the whole `.env`, so a secret such as `POSTGRES_PASSWORD` or `EBAY_CLIENT_SECRET` only reaches the services that use it.

### Sections and prefixes

Group variables into sections, each headed by a banner comment:

```env
# ==============================================================================
# Backend
# ==============================================================================
BACKEND_API_STR=/api/v1
```

- Every variable in a section starts with that section's name in upper case, followed by an underscore (for example, `BACKEND_` in the `Backend` section, `PROJECT_` in the `Project` section).
- Order the sections as `docker-compose.yml` orders its services: Project first, since every service uses it, then each service's sections, from Traefik to PGWeb. Keep that order in `.env`, `.env.example` and each `config.py`, and use the same banner comments in each `config.py`.
- In `docker-compose.yml`, list each service's variables in the order they appear in `.env.example`.

### Ports

Set each port once in `.env`. A service listens on that port inside the stack, Traefik routes to it there, and its healthcheck reads it from the environment, so no port is written into the code or the Compose files. Traefik is the exception: it always listens on 443, the HTTPS standard, inside its container, and `TRAEFIK_PORT` only sets the host port it's published on. That's the only port published on the host, apart from the admin tools' port on loopback and the dev stack's database port, for local database tools. Never pass a `TRAEFIK_` variable into the `traefik` service's environment under its own name: Traefik reads those as its own settings. Rename it there, as `DOMAIN: ${TRAEFIK_DOMAIN}` does.

## Pull requests

- Keep each pull request focused on a single change.
- Describe what changed and why.
