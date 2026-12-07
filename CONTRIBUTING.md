<!-- cspell: ignore docstrings, pyproject, selectinload -->
# Contributing to ISBNWatch

Thanks for your interest in contributing! This guide covers the conventions the project follows.

## Spell checking

The repository is spell checked with [CSpell](https://cspell.org). Configuration lives in `cspell.json`.

### Keep the dictionary small

The shared `words` list in `cspell.json` is intentionally kept short. A word may only be added to it when it appears in **three or more distinct files** that CSpell actually checks. Files listed in `ignorePaths` (or excluded by `.gitignore`) do not count toward the three.

For a word that appears in fewer than three files, ignore it in the file itself with an inline comment, using whatever comment syntax that file supports:

```python
# cspell: ignore Kazimer
```

When a word reaches three files, move it into `cspell.json` and remove the inline comments it replaces. When a word drops below three files, move it back out.


## Dependencies

Pin dependencies in `pyproject.toml` with the compatible release operator (`~=`) and a full version, for example `ruff~=0.17.2`. This allows patch updates (`>=0.17.2, <0.18`) while blocking upgrades that may break things.

The exception is `requires-python`, which stays a lower bound (`>=`). The exact interpreter version is set in `.python-version`.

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

## Models

Name model fields in camelCase, for example `imageUrl` and `priceCents`.

Declare every field with `Field`, giving it a `title` and a `description`. These appear in the OpenAPI schema.

```python
title: str = Field(
    title="Title",
    description="The book's title.",
)
```

When you add a models module under `app/models/`, import its models in `app/models/__init__.py`. That is what registers their tables.

## Database

The backend talks to Postgres asynchronously, through SQLModel's `AsyncSession`.

- Await every database call, such as `get`, `exec`, `merge`, `commit` and `rollback`. `add` is the exception, since it doesn't reach the database until the next commit.
- Load relationships up front with `selectinload`. In async code, reading a relationship that wasn't loaded raises an error instead of quietly running a query.
- Keep blocking calls, such as synchronous HTTP requests or `time.sleep`, out of `async` functions. They stall everything else running on the event loop.
- Tests that use the database are async and marked `@pytest.mark.anyio`.

## Scrapers

Each store front has a scraper in `app/services/scrapers/`. To add one:

- Add the store to `StoreFront` in `app/models/types.py`.
- Subclass `PriceScraper` and implement `scrape`, which returns a `ScrapedPrice`: the price and shipping cost in cents, with shipping `0` when it's free or not available. Raise `BookNotFoundError` when the store doesn't sell the book, and `PriceScrapeError` when the price can't be scraped.
- If the scraper needs settings, such as API keys, add them as an optional section (see below) and override `from_settings` to raise `ScraperNotConfiguredError` when they are missing. Store fronts without their settings can't be tracked, and the scrape job skips them.
- Register the scraper in `_REGISTRY` in `app/services/scrapers/registry.py`.

## Environment variables

Settings are read from a `.env` file at the repository root and loaded by `backend/app/core/config.py`.

### `.env` and `.env.example`

- `.env` holds your local values and is ignored by git. Never commit it.
- `.env.example` is committed and lists every variable with a safe default or placeholder. Never put real secrets in it.
- To get started, copy `.env.example` to `.env` and fill in your values.
- When you add, rename or remove a variable, update `.env.example` and `config.py` in the same pull request.

### Sections and prefixes

Group variables into sections, each headed by a banner comment:

```env
# ==============================================================================
# Backend
# ==============================================================================
BACKEND_API_STR=/api/v1
```

- Every variable in a section starts with that section's name in upper case, followed by an underscore (for example, `BACKEND_` in the `Backend` section, `PROJECT_` in the `Project` section).
- Keep the sections in the same order in `.env`, `.env.example` and `config.py`, and use the same banner comments in `config.py`.

## Pull requests

- Keep each pull request focused on a single change.
- Describe what changed and why.
