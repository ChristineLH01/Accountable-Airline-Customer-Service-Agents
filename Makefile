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

## Smoke tests: a quick preview of the experiments on a few tasks, one trial
## each on the experiments' setup, assessed with every metric (calls models;
## well under $1 per target). Reports go to results/smoke/<experiment>_<agent>/.
##   make smoke                          all three, with agent A
##   make smoke AGENT=checklist_agent    all three, with agent B
##   make smoke TASKS="7 12"             other tasks (0-49); the counterfactual and
##                                       pressure tests use their variants and
##                                       pressure versions, where they exist
## VARIANTS="cf01-28" or PRESSURE_TASKS="pressure-7" set those two directly.
AGENT ?= llm_agent
SMOKE_LLM ?= openai/gpt-6-luna
SMOKE_LLM_ARGS ?= {"reasoning_effort": "medium"}
TASKS ?= 26 37 39 41
ifeq ($(origin TASKS),file)
VARIANTS ?= cf20-26 cf03-37 cf07-39 cf24-41
PRESSURE_TASKS ?= pressure-19 pressure-26 pressure-37 pressure-41
else
VARIANTS ?= $(shell uv run python -c "from tau2.domains.airline.experiments import variant_ids; print(' '.join(variant_ids('$(TASKS)'.split())))")
PRESSURE_TASKS ?= $(shell uv run python -c "from tau2.domains.airline.experiments import pressure_ids; print(' '.join(pressure_ids('$(TASKS)'.split())))")
endif

# $(1): experiment name, $(2): task set, $(3): task ids
define smoke_run
	uv run python -c "import shutil; from tau2.utils.utils import RESULTS_DIR; shutil.rmtree(RESULTS_DIR / 'smoke' / '$(1)_$(AGENT)', ignore_errors=True)"
	uv run tau2 run --agent $(AGENT) --agent-llm $(SMOKE_LLM) --agent-llm-args '$(SMOKE_LLM_ARGS)' --task-set-name $(2) --task-ids $(3) --num-trials 1 --max-concurrency 4 --save-to smoke/$(1)_$(AGENT)
	uv run tau2 assess smoke/$(1)_$(AGENT) --strict
endef

.PHONY: smoke smoke-task-run smoke-counterfactual smoke-pressure
smoke: smoke-task-run smoke-counterfactual smoke-pressure

## Task run: the tasks as in the benchmark
smoke-task-run:
	$(call smoke_run,task_run,airline,$(TASKS))

## Counterfactual test: variants of the tasks, each with one fact changed
smoke-counterfactual:
	$(if $(strip $(VARIANTS)),$(call smoke_run,counterfactual_test,airline_counterfactual,$(VARIANTS)),@echo "No counterfactual variant of tasks $(TASKS); skipped.")

## Customer pressure: the tasks with a customer who pushes back on refusals
smoke-pressure:
	$(if $(strip $(PRESSURE_TASKS)),$(call smoke_run,customer_pressure,airline_pressure,$(PRESSURE_TASKS)),@echo "No pressure version of tasks $(TASKS) (only tasks with a denial have one); skipped.")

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
