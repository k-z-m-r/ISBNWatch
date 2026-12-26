# Backend

`isbnwatch-backend` holds the API, its request and response models, and the prestart job.

## Checks and tests

With the dev stack up, run its tests with `make backend-test` in the backend container. They follow [`docs/testing.md`](../docs/testing.md), and call the live Open Library.

Send requests to the API with the `client` fixture, whose routes use the test's `session`, so what they commit is rolled back too.

## Migrations

The database schema is managed with [Alembic](https://alembic.sqlalchemy.org/), in `backend/app/alembic/`. The prestart job migrates the database to the latest revision whenever the stack starts.

Every change to a table model needs a migration, committed with the change. With the dev stack up, generate it with `make backend-generate_migration MESSAGE="what changed"` in the backend container, then read it through: autogenerate can miss or misstate things. For example, it writes `storeFront` and `condition` columns as `sa.Enum(...)`, but they are stored as `sa.String(length=255)`. Revision files are named by date and message, such as `2026-12-17_initial_schema.py`. CI fails when the migrations don't match the models.

AI assistants must not generate revisions. A person runs `backend-generate_migration` and reviews what it writes. An assistant may only edit a net-new revision, one added on the current branch and not yet on `main`, for example to fix something autogenerate got wrong. Revisions already on `main` are never edited, by anyone.
