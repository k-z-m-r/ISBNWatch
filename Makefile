.DEFAULT_GOAL := help

.PHONY: help
help: ## Show this help
	@awk 'BEGIN {FS = ":.*## "} \
		/^##@/ {printf "\n%s\n", substr($$0, 5)} \
		/^[a-zA-Z_-]+:.*## / {printf "  %-16s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ==============================================================================
##@ Python
# ==============================================================================

.PHONY: python-format
python-format: ## Format Python code with Ruff
	uv run --all-packages ruff format

.PHONY: python-lint
python-lint: ## Lint Python code with Ruff, applying safe fixes
	uv run --all-packages ruff check --fix

.PHONY: python-check
python-check: ## Type check Python code with ty
	uv run --all-packages ty check

# ==============================================================================
##@ Backend
# ==============================================================================

.PHONY: backend-dev
backend-dev: ## Run the FastAPI app with auto-reload for development
	uv run --directory backend fastapi dev app/main.py

# ==============================================================================
##@ Project
# ==============================================================================

.PHONY: project-prek
project-prek: ## Run all pre-commit hooks on every file with prek
	uv run prek run --all-files --show-diff-on-failure

.PHONY: project-zizmor
project-zizmor: ## Audit GitHub Actions workflows with zizmor
	uv run zizmor .
