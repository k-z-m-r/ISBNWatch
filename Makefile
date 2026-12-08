.DEFAULT_GOAL := help

.PHONY: help
help: ## Show this help
	@awk 'BEGIN {FS = ":.*## "} \
		/^##@/ {printf "\n%s\n", substr($$0, 5)} \
		/^[a-zA-Z_-]+:.*## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ==============================================================================
##@ Python
# ==============================================================================

.PHONY: python-format
python-format: ## Format Python code with Ruff
	uv run --locked --all-packages ruff format

.PHONY: python-lint
python-lint: ## Lint Python code with Ruff, applying safe fixes
	uv run --locked --all-packages ruff check --fix

.PHONY: python-check
python-check: ## Type check Python code with ty
	uv run --locked --all-packages ty check

# ==============================================================================
##@ Backend
# ==============================================================================

.PHONY: backend-test
backend-test: ## Run the backend tests with coverage (inside the backend container)
	uv run --locked --directory backend coverage run -m pytest
	uv run --locked --directory backend coverage report

# ==============================================================================
##@ Scraper
# ==============================================================================

.PHONY: scraper-scrape
scraper-scrape: ## Save current prices now, by restarting the schedule (dev stack)
	docker compose -f docker-compose.yml -f docker-compose.dev.yml restart scraper

.PHONY: scraper-logs
scraper-logs: ## Follow the scraper's logs (dev stack)
	docker compose -f docker-compose.yml -f docker-compose.dev.yml logs -f scraper

.PHONY: scraper-test
scraper-test: ## Run the scraper tests with coverage (inside the scraper container)
	uv run --locked --directory scraper coverage run -m pytest
	uv run --locked --directory scraper coverage report

# ==============================================================================
##@ Shared
# ==============================================================================

.PHONY: shared-test
shared-test: ## Run the shared tests with coverage
	uv run --locked --directory shared coverage run -m pytest
	uv run --locked --directory shared coverage report

# ==============================================================================
##@ Docker
# ==============================================================================

.PHONY: docker-volumes-prod
docker-volumes-prod: ## Create the external volumes prod needs, if missing
	docker volume inspect db-data > /dev/null 2>&1 || docker volume create db-data

.PHONY: docker-up-dev
docker-up-dev: ## Start the dev stack and wait until it is healthy
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build -d --wait

.PHONY: docker-down-dev
docker-down-dev: ## Stop the dev stack and delete its database
	docker compose -f docker-compose.yml -f docker-compose.dev.yml down -v

.PHONY: docker-restart-dev
docker-restart-dev: ## Stop the dev stack, deleting its database, then start it again
	$(MAKE) docker-down-dev
	$(MAKE) docker-up-dev

.PHONY: docker-up-prod
docker-up-prod: docker-volumes-prod ## Start the prod stack and wait until it is healthy
	docker compose -f docker-compose.yml up --build -d --wait

.PHONY: docker-down-prod
docker-down-prod: ## Stop the prod stack
	docker compose -f docker-compose.yml down

.PHONY: docker-restart-prod
docker-restart-prod: ## Stop the prod stack, then start it again
	$(MAKE) docker-down-prod
	$(MAKE) docker-up-prod

# ==============================================================================
##@ Project
# ==============================================================================

.PHONY: project-prek
project-prek: ## Run all pre-commit hooks on every file with prek
	uv run --locked prek run --all-files --show-diff-on-failure

.PHONY: project-zizmor
project-zizmor: ## Audit GitHub Actions workflows with zizmor
	uv run --locked zizmor .
