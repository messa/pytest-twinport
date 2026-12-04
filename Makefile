UV ?= uv

.DEFAULT_GOAL := check
.PHONY: check lock-check lint format typecheck test

check: lock-check lint typecheck test

lock-check:
	$(UV) lock --check

lint:
	$(UV) run ruff check
	$(UV) run ruff format --check

format:
	$(UV) run ruff check --fix
	$(UV) run ruff format

# Code behind sys.platform checks is only type-checked for the platform given.
typecheck:
	$(UV) run mypy
	$(UV) run mypy --platform win32

# In parallel, so that the plugin is also used across xdist workers, like in CI.
test:
	$(UV) run pytest -n 4
