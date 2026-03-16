.PHONY: help install dev-install build test lint clean publish sandbox-init sandbox-run

help:
	@echo "Available targets:"
	@echo "  install      - Install the package"
	@echo "  dev-install  - Install the package in editable mode with dev dependencies"
	@echo "  build        - Build the package (wheel and sdist)"
	@echo "  test         - Run tests using pytest"
	@echo "  lint         - Run linting using ruff"
	@echo "  clean        - Remove build artifacts"
	@echo "  publish      - Build and publish the package to PyPI"
	@echo "  sandbox-init - Initialize the sandbox testing project"
	@echo "  sandbox-run  - Run a sample swarm against the sandbox project"

install:
	pip install .

dev-install:
	pip install -e ".[dev]"

build:
	hatch build

test:
	pytest

lint:
	ruff check .

clean:
	rm -rf dist/ build/ *.egg-info .pytest_cache .ruff_cache

publish: build
	hatch publish

sandbox-init:
	PYTHONPATH=. /usr/bin/python3 examples/sandbox/manage.py claude_swarm_init

sandbox-run:
	PYTHONPATH=. /usr/bin/python3 scripts/run_swarm.py
