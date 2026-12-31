# Environment variables

Settings are read from a `.env` file at the repository root. `ProjectSettings` and `DatabaseSettings` in `shared/shared/config.py` hold the settings every service needs, and each service's `Settings` inherits both and adds its own sections:

- `backend/app/core/config.py` for the backend.
- `scraper/scraper/config.py` for the scraper.

## `.env` and `.env.example`

- `.env` holds your local values and is ignored by git. Never commit it.
- `.env.example` is committed and lists every variable with a safe default or placeholder. Never put real secrets in it.
- To get started, copy `.env.example` to `.env` and fill in your values.
- The Compose files give each variable its `.env.example` value as a default, written `${VAR:-value}`, so `.env` can leave out any variable it doesn't change. Optional ones default to empty, `${VAR:-}`. The three with no safe default, `PROJECT_EMAIL`, `PROJECT_URL` and `POSTGRES_PASSWORD`, are required, `${VAR:?Variable not set}`: Compose refuses to start without them.
- `make docker-up-prod` refuses to start while a critical placeholder, such as `POSTGRES_PASSWORD`, still has its `.env.example` value in `.env`. When you add a placeholder that prod mustn't run with, add its name to `CRITICAL_PLACEHOLDERS` in the `Makefile`.
- When you add, rename or remove a variable, update `.env.example`, the `config.py` that reads it, and the `environment:` of each service that reads it in `docker-compose.yml`, in the same pull request. Write it in one of the three forms above everywhere Compose reads it, with the same default as `.env.example`. Project and Postgres variables go in the `x-project-env` and `x-database-env` anchors.

Each service gets only the variables it reads, never the whole `.env`, so a secret such as `POSTGRES_PASSWORD` or `EBAY_CLIENT_SECRET` only reaches the services that use it.

## Sections and prefixes

Group variables into sections, each headed by a banner comment:

```env
# ==============================================================================
# Backend
# ==============================================================================
BACKEND_API_STR=/api/v1
```

- Every variable in a section starts with that section's name in upper case, followed by an underscore (for example, `BACKEND_` in the `Backend` section, `PROJECT_` in the `Project` section).
- Order the sections as `docker-compose.yml` orders its services: Project first, since every service uses it, then each service's sections, from Traefik to Mailpit. Keep that order in `.env`, `.env.example` and each `config.py`, and use the same banner comments in each `config.py`.
- In `docker-compose.yml`, list each service's variables in the order they appear in `.env.example`.

## Ports

Set each port once in `.env`. A service listens on that port inside the stack, Traefik routes to it there, and its healthcheck reads it from the environment, so no port is written into the code or the Compose files. Traefik is the exception: it always listens on 443, the HTTPS standard, inside its container, and `TRAEFIK_PORT` only sets the host port it's published on. That's the only port published on the host, apart from the admin tools' port on loopback and the dev stack's database port, for local database tools. Never pass a `TRAEFIK_` variable into the `traefik` service's environment under its own name: Traefik reads those as its own settings. Rename it there, as `DOMAIN: ${TRAEFIK_DOMAIN}` does.
