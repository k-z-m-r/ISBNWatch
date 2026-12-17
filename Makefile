.DEFAULT_GOAL := help

COMPOSE_DEV := docker compose -f docker-compose.yml -f docker-compose.dev.yml
COMPOSE_PROD := docker compose -f docker-compose.yml

.PHONY: help
help: ## Show this help
	@awk 'BEGIN {FS = ":.*## "} \
		/^##@/ {printf "\n%s\n", substr($$0, 5)} \
		/^[a-zA-Z_-]+:.*## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ==============================================================================
##@ Python
# ==============================================================================

.PHONY: python-check python-format python-lint

python-check: backend-check scraper-check shared-check ## Type check every package with ty

python-format: backend-format scraper-format shared-format ## Format every package with Ruff

python-lint: backend-lint scraper-lint shared-lint ## Lint every package with Ruff, applying safe fixes

# ==============================================================================
##@ Backend
# ==============================================================================

.PHONY: backend-check backend-check_migrations backend-check_migrations-dev backend-format backend-generate_migration backend-generate_migration-dev backend-lint backend-test backend-test-dev

backend-check: ## Type check the backend code with ty
	uv run --locked --all-packages ty check backend

backend-check_migrations: ## Check the migrations match the models, with Alembic
	uv run --locked --directory backend alembic check

backend-check_migrations-dev: ## Check the migrations match the models in the dev stack's backend container
	$(COMPOSE_DEV) exec -T backend make backend-check_migrations

backend-format: ## Format the backend code with Ruff
	uv run --locked --all-packages ruff format backend

backend-generate_migration: ## Generate a migration from the model changes, named by MESSAGE, with Alembic
	uv run --locked --directory backend alembic revision --autogenerate -m "$(MESSAGE)"

backend-generate_migration-dev: ## Generate a migration in the dev stack's backend container, named by MESSAGE
	$(COMPOSE_DEV) exec -T backend make backend-generate_migration MESSAGE="$(MESSAGE)"

backend-lint: ## Lint the backend code with Ruff, applying safe fixes
	uv run --locked --all-packages ruff check --fix backend

backend-test: ## Run the backend tests with coverage
	uv run --locked --directory backend coverage run -m pytest
	uv run --locked --directory backend coverage report

backend-test-dev: ## Run the backend tests in the dev stack's backend container
	$(COMPOSE_DEV) exec -T backend make backend-test

# ==============================================================================
##@ Frontend
# ==============================================================================

.PHONY: frontend-check frontend-format frontend-generate_client frontend-generate_client-dev frontend-install frontend-lint frontend-test

frontend-check: ## Type check the frontend code with TypeScript
	cd frontend && npm exec --no -- tsc

frontend-format: ## Format the frontend code with Biome
	cd frontend && npm exec --no -- biome format --write

frontend-generate_client: ## Generate the API client from the dev stack's backend, from the frontend container
	cd frontend && npm exec --no -- openapi-ts

frontend-generate_client-dev: ## Generate the API client in the dev stack's frontend container
	$(COMPOSE_DEV) exec -T frontend make frontend-generate_client

frontend-install: ## Install the frontend dependencies from the lockfile
	npm --prefix frontend ci

frontend-lint: ## Lint the frontend code with Biome, applying safe fixes
	cd frontend && npm exec --no -- biome lint --write

frontend-test: ## Run the frontend tests with coverage
	cd frontend && npm exec --no -- vitest run --coverage

# ==============================================================================
##@ Scraper
# ==============================================================================

.PHONY: scraper-check scraper-format scraper-lint scraper-scrape scraper-scrape-dev scraper-scrape-prod scraper-test scraper-test-dev

scraper-check: ## Type check the scraper code with ty
	uv run --locked --all-packages ty check scraper

scraper-format: ## Format the scraper code with Ruff
	uv run --locked --all-packages ruff format scraper

scraper-lint: ## Lint the scraper code with Ruff, applying safe fixes
	uv run --locked --all-packages ruff check --fix scraper

scraper-scrape: ## Scrape every active interest now
	uv run --locked --directory scraper python -m scraper.scrape

scraper-scrape-dev: ## Scrape every active interest now in the dev stack's scraper container
	$(COMPOSE_DEV) exec -T scraper make scraper-scrape

scraper-scrape-prod: ## Scrape every active interest now in the prod stack's scraper container
	$(COMPOSE_PROD) exec -T scraper python -m scraper.scrape

scraper-test: ## Run the scraper tests with coverage
	uv run --locked --directory scraper coverage run -m pytest
	uv run --locked --directory scraper coverage report

scraper-test-dev: ## Run the scraper tests in the dev stack's scraper container
	$(COMPOSE_DEV) exec -T scraper make scraper-test

# ==============================================================================
##@ Shared
# ==============================================================================

.PHONY: shared-check shared-format shared-lint shared-test

shared-check: ## Type check the shared code with ty
	uv run --locked --all-packages ty check shared

shared-format: ## Format the shared code with Ruff
	uv run --locked --all-packages ruff format shared

shared-lint: ## Lint the shared code with Ruff, applying safe fixes
	uv run --locked --all-packages ruff check --fix shared

shared-test: ## Run the shared tests with coverage
	uv run --locked --directory shared coverage run -m pytest
	uv run --locked --directory shared coverage report

# ==============================================================================
##@ Docker
# ==============================================================================

.PHONY: docker-volumes-prod docker-up-dev docker-down-dev docker-restart-dev docker-up-prod docker-down-prod docker-restart-prod

docker-volumes-prod: ## Create the external volumes prod needs, if missing
	docker volume inspect db-data > /dev/null 2>&1 || docker volume create db-data

docker-up-dev: ## Start the dev stack and wait until it is healthy
	$(COMPOSE_DEV) up --build -d --wait

docker-down-dev: ## Stop the dev stack and delete its database
	$(COMPOSE_DEV) down -v

docker-restart-dev: ## Stop the dev stack, deleting its database, then start it again
	$(MAKE) docker-down-dev
	$(MAKE) docker-up-dev

docker-up-prod: docker-volumes-prod ## Start the prod stack and wait until it is healthy
	$(COMPOSE_PROD) up --build -d --wait

docker-down-prod: ## Stop the prod stack
	$(COMPOSE_PROD) down

docker-restart-prod: ## Stop the prod stack, then start it again
	$(MAKE) docker-down-prod
	$(MAKE) docker-up-prod

# ==============================================================================
##@ Project
# ==============================================================================

.PHONY: project-prek project-typos project-zizmor

project-prek: ## Run all pre-commit hooks on every file with prek
	uv run --locked prek run --all-files --show-diff-on-failure

project-typos: ## Check spelling with Typos
	uv run --locked typos

project-zizmor: ## Audit GitHub Actions workflows with zizmor
	uv run --locked zizmor .
