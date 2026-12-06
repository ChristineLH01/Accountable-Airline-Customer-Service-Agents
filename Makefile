# Default target
.PHONY: all
all: help

## Clean up generated files and virtual environment
.PHONY: clean
clean:
	rm -rf .venv
	rm -rf __pycache__
	rm -rf *.egg-info
	rm -rf .pytest_cache
	rm -rf dist
	rm -rf build

## Run the test suite (requires: uv sync --extra dev)
.PHONY: test
test:
	uv run pytest tests/

## Run the tests that call live model APIs (requires API keys; may incur costs)
.PHONY: test-live
test-live:
	uv run pytest tests/ --run-live-api -m live_api

## Smoke test: one task, one trial, every metric (calls models; a few cents).
## `make smoke AGENT=self_check_agent` runs agent B.
AGENT ?= llm_agent
.PHONY: smoke
smoke:
	uv run python -c "import shutil; from tau2.utils.utils import RESULTS_DIR; shutil.rmtree(RESULTS_DIR / 'smoke' / '$(AGENT)_task7_t1', ignore_errors=True)"
	uv run tau2 run --agent $(AGENT) --task-ids 7 --num-trials 1 --save-to smoke/$(AGENT)_task7_t1
	uv run tau2 assess smoke/$(AGENT)_task7_t1 --strict

## Start the Environment CLI for interacting with domain environments
.PHONY: env-cli
env-cli:
	uv run python -m tau2.environment.utils.interface_agent

## Lint code with ruff
.PHONY: lint
lint:
	uv run ruff check .

## Format code with ruff
.PHONY: format
format:
	uv run ruff format .

## Lint and fix issues automatically
.PHONY: lint-fix
lint-fix:
	uv run ruff check --fix .

## Run both linting and formatting
.PHONY: check-all
check-all: lint format

## Install pre-commit hooks
.PHONY: setup-hooks
setup-hooks:
	uv run pre-commit install

## Display online help for commonly used targets in this Makefile
.PHONY: help
help:
	@awk '/^[a-zA-Z_\/\.0-9-]+:/ {        \
		nb = sub( /^## /, "", helpMsg );  \
		if (nb)                           \
			print  $$1 "\t" helpMsg;      \
	}                                     \
	{ helpMsg = $$0 }' $(MAKEFILE_LIST) | \
	column -ts $$'\t' |                   \
	expand -t 1 |                         \
	grep --color '^[^ ]*'
