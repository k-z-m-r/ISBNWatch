.DEFAULT_GOAL := help

# Dev also runs the `tools` profile (pgweb) and the `mail` profile (Mailpit),
# which prod only starts on request.
COMPOSE_DEV := docker compose -f docker-compose.yml -f docker-compose.dev.yml --profile tools --profile mail
COMPOSE_PROD := docker compose -f docker-compose.yml

# Container targets run inside their service's container: a dev container, or
# `docker compose -f docker-compose.yml -f docker-compose.dev.yml exec <service> bash`.
# Docker creates /.dockerenv in every container.
.PHONY: _project-check_container
_project-check_container:
	@test -f /.dockerenv || { echo "Run this inside its service's container." >&2; exit 1; }

# Placeholders in .env.example that prod must not run with. `docker-up-prod`
# refuses to start while any of them still has its .env.example value in .env.
CRITICAL_PLACEHOLDERS := PROJECT_EMAIL POSTGRES_PASSWORD

.PHONY: _project-check_env
_project-check_env:
	@for var in $(CRITICAL_PLACEHOLDERS); do \
		if [ "$$(sed -n "s/^$$var=//p" .env)" = "$$(sed -n "s/^$$var=//p" .env.example)" ]; then \
			echo "Change $$var in .env: it still has the .env.example placeholder." >&2; \
			failed=1; \
		fi; \
	done; \
	[ -z "$$failed" ]

.PHONY: help
help: ## Show this help
	@awk 'BEGIN {FS = ":.*## "} \
		/^##@/ {printf "\n%s\n", substr($$0, 5)} \
		/^[a-zA-Z_-]+:.*## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ==============================================================================
##@ Python
# ==============================================================================

.PHONY: python-check python-format python-lint

python-check: backend-check scraper-check shared-check scripts-check ## Type check every package and the scripts with ty

python-format: backend-format scraper-format shared-format scripts-format ## Format every package and the scripts with Ruff

python-lint: backend-lint scraper-lint shared-lint scripts-lint ## Lint every package and the scripts with Ruff, applying safe fixes

# ==============================================================================
##@ Backend
# ==============================================================================

.PHONY: backend-check backend-check_migrations backend-format backend-generate_migration backend-lint backend-test

backend-check: ## Type check the backend code with ty
	uv run --locked --group dev --all-packages ty check --project backend

backend-check_migrations: _project-check_container ## Check the migrations match the models, with Alembic, in the backend container
	alembic -c backend/alembic.ini check

backend-format: ## Format the backend code with Ruff
	uv run --locked --group dev --all-packages ruff format backend

backend-generate_migration: _project-check_container ## Generate a migration from the model changes, named by MESSAGE, with Alembic, in the backend container
	alembic -c backend/alembic.ini revision --autogenerate -m "$(MESSAGE)"

backend-lint: ## Lint the backend code with Ruff, applying safe fixes
	uv run --locked --group dev --all-packages ruff check --fix backend

backend-test: _project-check_container ## Run the backend tests with coverage, in the backend container
	uv run --locked --group dev --directory backend coverage run -m pytest
	uv run --locked --group dev --directory backend coverage report

# ==============================================================================
##@ Scripts
# ==============================================================================

.PHONY: scripts-check scripts-format scripts-lint

scripts-check: ## Type check the scripts with ty
	uv run --locked --group dev ty check scripts

scripts-format: ## Format the scripts with Ruff
	uv run --locked --group dev ruff format scripts

scripts-lint: ## Lint the scripts with Ruff, applying safe fixes
	uv run --locked --group dev ruff check --fix scripts

# ==============================================================================
##@ Frontend
# ==============================================================================

.PHONY: frontend-check frontend-format frontend-generate_client frontend-install frontend-lint frontend-test

frontend-check: ## Type check the frontend code with TypeScript
	cd frontend && npm exec --no -- tsc

frontend-format: ## Format the frontend code with Biome
	cd frontend && npm exec --no -- biome format --write

frontend-generate_client: _project-check_container ## Generate the API client from the dev stack's backend, in the frontend container
	cd frontend && npm exec --no -- openapi-ts

frontend-install: ## Install the frontend dependencies from the lockfile
	npm --prefix frontend ci

frontend-lint: ## Lint the frontend code and sort its imports with Biome, applying safe fixes
	cd frontend && npm exec --no -- biome check --write --formatter-enabled=false

frontend-test: _project-check_container ## Run the frontend tests with coverage, in the frontend container
	cd frontend && npm exec --no -- vitest run --coverage

# ==============================================================================
##@ Scraper
# ==============================================================================

.PHONY: scraper-check scraper-format scraper-lint scraper-scrape scraper-test

scraper-check: ## Type check the scraper code with ty
	uv run --locked --group dev --all-packages ty check --project scraper

scraper-format: ## Format the scraper code with Ruff
	uv run --locked --group dev --all-packages ruff format scraper

scraper-lint: ## Lint the scraper code with Ruff, applying safe fixes
	uv run --locked --group dev --all-packages ruff check --fix scraper

scraper-scrape: _project-check_container ## Scrape every active interest now, in the scraper container
	python -m scraper.scrape

scraper-test: _project-check_container ## Run the scraper tests with coverage, in the scraper container
	uv run --locked --group dev --directory scraper coverage run -m pytest
	uv run --locked --group dev --directory scraper coverage report

# ==============================================================================
##@ Shared
# ==============================================================================

.PHONY: shared-check shared-format shared-lint shared-test

shared-check: ## Type check the shared code with ty
	uv run --locked --group dev --all-packages ty check --project shared

shared-format: ## Format the shared code with Ruff
	uv run --locked --group dev --all-packages ruff format shared

shared-lint: ## Lint the shared code with Ruff, applying safe fixes
	uv run --locked --group dev --all-packages ruff check --fix shared

shared-test: ## Run the shared tests with coverage
	uv run --locked --group dev --directory shared coverage run -m pytest
	uv run --locked --group dev --directory shared coverage report

# ==============================================================================
##@ Traefik
# ==============================================================================

.PHONY: _traefik-check_mkcert traefik-generate_cert

# mkcert must be installed on the host, and on Linux it needs certutil to add its
# authority to the browsers.
_traefik-check_mkcert:
	@command -v mkcert >/dev/null || { echo "Install mkcert first." >&2; exit 1; }
	@if [ "$$(uname -s)" = Linux ] && ! command -v certutil >/dev/null; then echo "Install certutil first (libnss3-tools on Debian and Ubuntu, nss-tools on Fedora)." >&2; exit 1; fi

# TRAEFIK_DOMAIN has the same default as in docker-compose.yml.
traefik-generate_cert: _traefik-check_mkcert ## Generate a locally trusted certificate for TRAEFIK_DOMAIN and localhost with mkcert
	mkcert -install
	mkdir -p traefik/certs
	set -a && . ./.env && set +a && mkcert -cert-file traefik/certs/cert.pem -key-file traefik/certs/key.pem "$${TRAEFIK_DOMAIN:-isbnwatch.localhost}" localhost 127.0.0.1 ::1

# ==============================================================================
##@ Docker
# ==============================================================================

.PHONY: docker-check docker-volumes-prod docker-up-dev docker-down-dev docker-restart-dev docker-up-prod docker-down-prod docker-restart-prod docker-up-ci docker-down-ci

# Compose only warns about a variable that isn't set, so any warning fails too.
docker-check: ## Check every stack's Compose files with docker compose config
	@for compose in "$(COMPOSE_PROD)" "$(COMPOSE_DEV)" "$(COMPOSE_DEV) -f docker-compose.ci.yml"; do \
		output=$$($$compose --env-file .env.example config --quiet 2>&1); status=$$?; \
		if [ $$status -ne 0 ] || [ -n "$$output" ]; then \
			echo "$$compose:" >&2; echo "$$output" >&2; exit 1; \
		fi; \
	done

docker-volumes-prod: ## Create the external volumes prod needs, if missing
	docker volume inspect isbnwatch-db-data > /dev/null 2>&1 || docker volume create isbnwatch-db-data

docker-up-dev: ## Start the dev stack and wait until it is healthy
	$(COMPOSE_DEV) up --build -d --wait

docker-down-dev: ## Stop the dev stack and delete its database
	$(COMPOSE_DEV) down -v

docker-restart-dev: ## Stop the dev stack, deleting its database, then start it again
	$(MAKE) docker-down-dev
	$(MAKE) docker-up-dev

docker-up-prod: _project-check_env docker-volumes-prod ## Start the prod stack and wait until it is healthy
	$(COMPOSE_PROD) up --build -d --wait

docker-down-prod: ## Stop the prod stack
	$(COMPOSE_PROD) down

docker-restart-prod: ## Stop the prod stack, then start it again
	$(MAKE) docker-down-prod
	$(MAKE) docker-up-prod

docker-up-ci: ## Start the dev stack with CI's changes and wait until it is healthy
	$(COMPOSE_DEV) -f docker-compose.ci.yml up --build -d --wait

docker-down-ci: ## Stop the CI stack and delete its database
	$(COMPOSE_DEV) -f docker-compose.ci.yml down -v

# ==============================================================================
##@ Database
# ==============================================================================

.PHONY: db-backup-prod db-restore-prod

db-backup-prod: ## Back up the prod database into backups/, named by the time in UTC
	mkdir -p backups
	file=backups/isbnwatch-$$(date -u +%Y-%m-%dT%H-%M-%SZ).dump; \
	$(COMPOSE_PROD) exec -T db sh -c 'pg_dump --format=custom -U "$$POSTGRES_USER" "$$POSTGRES_DB"' > "$$file" \
		|| { rm -f "$$file"; exit 1; }; \
	echo "Saved $$file"

db-restore-prod: ## Restore the prod database from FILE, a dump made by db-backup-prod
	@test -f "$(FILE)" || { echo "Set FILE to a dump, for example FILE=backups/<name>.dump" >&2; exit 1; }
	$(COMPOSE_PROD) stop backend scraper
	$(COMPOSE_PROD) exec -T db sh -c 'pg_restore --clean --if-exists --single-transaction -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"' < "$(FILE)"; \
	status=$$?; \
	$(COMPOSE_PROD) start backend scraper; \
	exit $$status

# ==============================================================================
##@ Project
# ==============================================================================

.PHONY: project-prek project-typos project-versions project-zizmor

project-prek: ## Run all pre-commit hooks on every file with prek
	uv run --locked --group dev prek run --all-files --show-diff-on-failure

project-typos: ## Check spelling with Typos
	uv run --locked --group dev typos

project-versions: ## Check that versions written in several places agree
	uv run --locked python scripts/check_versions.py

project-zizmor: ## Audit GitHub Actions workflows with zizmor
	uv run --locked --group dev zizmor .
