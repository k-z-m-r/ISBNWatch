# Dependencies

Pin dependencies in `pyproject.toml` with the compatible release operator (`~=`) and a full version, for example `ruff~=0.17.2`. This allows patch updates (`>=0.17.2, <0.18`) while blocking upgrades that may break things.

The exception is `requires-python`, which stays a lower bound (`>=`). The exact interpreter version is set in `.python-version`.

Dependency groups, such as `dev`, are opt-in: every `pyproject.toml` sets `default-groups = []`, so uv installs none unless a command asks for one. Make targets that need dev tools, such as the tests, linters and type checks, pass `--group dev`. Targets that also run in prod containers, such as `scraper-scrape`, call Python directly instead of `uv run`: prod containers run as a user uv can't write a cache for, and the image's virtual environment is already on `PATH`. The Dockerfiles' dev stages sync with `--group dev`, and their prod stages without it.

## Bumping versions

Every pin is bumped by hand. Take releases at least 7 days old, so a broken one has time to be pulled, and bump each pin together with its lock file, in the style it's pinned in.

uv and npm lock a range's newest release, however new, so give them the date 7 days ago, written `<date>` below, such as `2026-12-21`.

### Python packages

Pinned with `~=` in the four `pyproject.toml`s, and locked in `uv.lock`.

- See what's out of date: `uv tree --outdated --all-groups --depth 1`.
- Within a pin's range, such as `fastapi~=0.168.1` to 0.168.4: `uv lock --upgrade-package fastapi --exclude-newer <date>`.
- Every package within its range, including the ones pulled in by others: `uv lock --upgrade --exclude-newer <date>`.
- Past it: raise the pin, such as to `fastapi~=0.169.0`, then `uv lock --exclude-newer <date>`.
- Then run `uv lock` without the date: `--exclude-newer` saves it in `uv.lock`, where it would hold back later bumps. This drops it and keeps the locked versions.
- A pin on a release newer than the date fails to resolve. Give that package, and any it requires an exact version of, a date of its own: `--exclude-newer-package <package>=<its release's date>`.
- Keep `psycopg` and `psycopg-binary` on the same version: psycopg only uses a binary of its own version.
- Check: `make python-check`, then each package's tests.

### Frontend packages

Pinned with `~` in `frontend/package.json`, and locked in `frontend/package-lock.json`. Run these in the frontend dev container.

- See what's out of date: `npm outdated --prefix frontend`.
- Within a range, such as `"axios": "~1.22.0"` to 1.22.3: `npm update axios --before <date> --prefix frontend`.
- Every package within its range, including the ones pulled in by others: `npm update --before <date> --prefix frontend`.
- Past it: raise the range, such as to `"axios": "~1.23.0"`, then `npm install --before <date> --prefix frontend`.
- A range on a release newer than the date fails with `ETARGET`, and npm has no date per package. Lower that range to its newest release before the date, run the bump, then put the range back and run `npm install --prefix frontend`.
- `@hey-api/openapi-ts` changes the generated client: also run `make frontend-generate_client`, and commit both.
- Check: `make frontend-check`, `make frontend-lint` and `make frontend-test`.

### Images

Pinned by tag and digest, such as `postgres:18.7@sha256:…`, in the Dockerfiles and `docker-compose.yml`.

- See what's out of date: the image's tags on Docker Hub or GHCR.
- Bump: the new tag and its digest together, the digest from `docker buildx imagetools inspect <image>:<tag>` (its `Digest:` line).
- Postgres major versions: the database files don't carry over. Back up with `make db-backup-prod`, start the new version on an empty volume, and restore with `make db-restore-prod FILE=…`.
- Check: `make docker-check`, then `make docker-up-dev` and the tests.

### GitHub Actions

Pinned by commit, with the version in a comment, such as `actions/checkout@3d3c… # v7.0.1`.

- See what's out of date: `gh release view --repo <owner>/<action>`.
- Bump: the release's commit, from `gh api repos/<owner>/<action>/commits/<tag> --jq .sha`, with its version in the comment, in every step that uses the action.
- Check: `make project-zizmor`.

### prek hooks

Pinned by commit, with the version in a `# frozen:` comment, in `.pre-commit-config.yaml`.

- Bump: `uv run --group dev prek update --freeze --cooldown-days 7`.
- Check: `make project-prek`.

### Python, uv and Node

Their versions are written in more than one place: see [Versions in several places](#versions-in-several-places).

## Versions in several places

Some versions are written in more than one file: ISBNWatch's own, Node's, and Python's and uv's minor versions. `scripts/check_versions.py` lists each group's copies, and fails, printing them, when a group disagrees or a copy can't be found. `make project-versions` runs it, and so does prek, on commit and in CI. Change every copy of a version in the same PR.

To add a copy or a group, add it to `GROUPS` in the script, with a regex that matches exactly one line of its file.
