# Shared

`isbnwatch-shared` holds what the services share: the table models, the settings every service needs, and the logging setup.

## Checks and tests

Run its tests from the host with `make shared-test`. They follow [`docs/testing.md`](../docs/testing.md), and need no database or stack.
