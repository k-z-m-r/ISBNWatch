# Dependencies

Pin dependencies in `pyproject.toml` with the compatible release operator (`~=`) and a full version, for example `ruff~=0.17.2`. This allows patch updates (`>=0.17.2, <0.18`) while blocking upgrades that may break things.

The exception is `requires-python`, which stays a lower bound (`>=`). The exact interpreter version is set in `.python-version`.

Dependency groups, such as `dev`, are opt-in: every `pyproject.toml` sets `default-groups = []`, so uv installs none unless a command asks for one. Make targets that need dev tools, such as the tests, linters and type checks, pass `--group dev`. Targets that also run in prod containers, such as `scraper-scrape`, call Python directly instead of `uv run`: prod containers run as a user uv can't write a cache for, and the image's virtual environment is already on `PATH`. The Dockerfiles' dev stages sync with `--group dev`, and their prod stages without it.

## Updates

Every pin is bumped by hand. Keep `psycopg` and `psycopg-binary` on the same version: psycopg only uses a binary of its own version.

- `@hey-api/openapi-ts`: a new version changes the generated client. Bump it in `frontend/package.json`, run `make frontend-generate_client` in the frontend dev container, and commit both.
- Postgres major versions: the database files don't carry over to a new major version. Back up with `make db-backup-prod`, start the new version on an empty volume, and restore with `make db-restore-prod FILE=…`.
- Python's, uv's and Node's versions are written in more than one place: see [Versions in several places](#versions-in-several-places).

## Versions in several places

Some versions are written in more than one file: ISBNWatch's own, Node's, and Python's and uv's minor versions. `scripts/check_versions.py` lists each group's copies, and fails, printing them, when a group disagrees or a copy can't be found. `make project-versions` runs it, and so does prek, on commit and in CI. Change every copy of a version in the same PR.

To add a copy or a group, add it to `GROUPS` in the script, with a regex that matches exactly one line of its file.
