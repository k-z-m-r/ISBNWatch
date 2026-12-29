# Contributing to ISBNWatch

## Workflow

Branch from `dev`, and open your pull request into `dev`. `main` only takes merges from `dev`, for releases.

Before opening it, run `make project-prek`, which lints, formats, type checks and spell checks everything, and the tests of each package you changed. CI runs the same checks on every pull request.

## Where things are documented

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

## Spell checking

The repository is spell checked with [Typos](https://github.com/crate-ci/typos). It only flags known misspellings, not words it doesn't recognize, so names and jargon need no special handling.

Run it with `make project-typos`. It also runs as a prek hook, so `make project-prek` and every commit check spelling. It reports typos but never fixes them.

If Typos flags a word that is spelled that way on purpose, allow it in `[tool.typos.default.extend-words]` in the root `pyproject.toml` by mapping the word to itself, as in `word = "word"`.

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

## Pull requests

- Keep each pull request focused on a single change.
- Describe what changed and why.
