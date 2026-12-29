# Development

## Packages

The repository is a uv workspace with three Python packages, next to the frontend. Each has a README:

- [`shared/`](../shared/README.md)
- [`backend/`](../backend/README.md)
- [`scraper/`](../scraper/README.md)
- [`frontend/`](../frontend/README.md)

## Makefile targets

The Makefile is the one place project commands live. Any command run more than once gets a target, and CI and these docs call the target instead of repeating the command. Run `make help` to list them.

Name targets `<service>-<action>`, adding `-<deployment>` only when the target acts on a whole stack or on prod:

- `<service>-<action>` runs where you call it. For example, `python-lint` and `shared-test` run on the host, and `backend-test` runs inside the backend container. Container targets refuse to run outside a container: open the service's dev container, or run `docker compose -f docker-compose.yml -f docker-compose.dev.yml exec <service> bash`, then run the target there. CI does the same with `exec -T <service> make <target>`.
- `<service>-<action>-<deployment>` acts on that stack from the host. For example, `docker-up-prod` starts the prod stack.

Each package, and `scripts/`, has its own `-check`, `-format` and `-lint` targets, such as `backend-lint`. The `python-` targets run them for all of them.

Targets that only other targets use, such as the `_project-check_container` check, start with an underscore and have no `## ` help comment, so `make help` doesn't list them.

Dockerfile `CMD`s, Compose `command:`s and healthchecks stay as they are: they define how containers run, not commands people type.

## Dev containers

There is a dev container for each service, in `.devcontainer/backend/`, `.devcontainer/frontend/` and `.devcontainer/scraper/`. Open the one for the package you're working on; VS Code asks which when you reopen the repository in a container.

Each container has only its own package's dependencies, plus `shared`. Imports from the other service show as unresolved there, which is expected: work on that code in its own container.

## Mailpit

The dev stack runs Mailpit, which catches every email the scraper sends: `make docker-up-dev` starts it with the `mail` profile. Inside the stack, it answers at `SMTP_HOST` and `SMTP_PORT`, so it stands in for the server in `.env`, and dev never sends real email. Set `SMTP_SECURITY=plain` in dev, since Mailpit has no TLS. It accepts any `SMTP_USER` and `SMTP_PASSWORD`.

Its inbox is at `http://localhost:8080/mailpit/`.
