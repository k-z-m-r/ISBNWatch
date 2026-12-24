# Dependencies

Pin dependencies in `pyproject.toml` with the compatible release operator (`~=`) and a full version, for example `ruff~=0.17.2`. This allows patch updates (`>=0.17.2, <0.18`) while blocking upgrades that may break things.

The exception is `requires-python`, which stays a lower bound (`>=`). The exact interpreter version is set in `.python-version`.

Dependency groups, such as `dev`, are opt-in: every `pyproject.toml` sets `default-groups = []`, so uv installs none unless a command asks for one. Make targets that need dev tools, such as the tests, linters and type checks, pass `--group dev`. Targets that also run in prod containers, such as `scraper-scrape`, call Python directly instead of `uv run`: prod containers run as a user uv can't write a cache for, and the image's virtual environment is already on `PATH`. The Dockerfiles' dev stages sync with `--group dev`, and their prod stages without it.

## Updates

Dependabot, configured in `.github/dependabot.yml`, checks every pin each week: the Python packages (uv), the frontend's packages (npm), the images in the Dockerfiles and Compose files, the GitHub Actions and the prek hooks. It opens one grouped PR per ecosystem against `dev`, only for releases at least 7 days old. Review it like any other PR.

For the Python packages, it raises each `~=` pin to the new version. Declare dependencies without extras, such as `psycopg` and `psycopg-binary` instead of `psycopg[binary]`: Dependabot can't read the version of a dependency with extras, and one it can't read drops the whole group's update. Keep `psycopg` and `psycopg-binary` on the same version: psycopg only uses a binary of its own version.

It skips what has to be updated by hand:

- `@hey-api/openapi-ts`, since a new version changes the generated client. Bump it in `frontend/package.json`, run `make frontend-generate_client` in the frontend dev container, and commit both.
- Postgres major versions, since the database files don't carry over to a new major version. Back up with `make db-backup-prod`, start the new version on an empty volume, and restore with `make db-restore-prod FILE=…`.
- Python and uv minor versions, and every Node version, since each is pinned in more than one place. Update all of a version's pins in one PR:
  - Python: the `python` image in `backend/Dockerfile` and `scraper/Dockerfile`, and `.python-version`.
  - uv: the `ghcr.io/astral-sh/uv` image in `backend/Dockerfile` and `scraper/Dockerfile`, and `uv_build` in the three packages' `pyproject.toml`.
  - Node: the `node` image in `frontend/Dockerfile`, and `node-version` in `.github/workflows/static.yml` and `.github/workflows/tests.yml`.

  Dependabot still updates Python and uv patch versions, which none of the other pins need.
