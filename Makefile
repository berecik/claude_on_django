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
	@echo "  sandbox-test - Run tests within the sandbox project"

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
	rm -rf examples/sandbox

publish: build
	hatch publish

sandbox-init:
	rm -rf examples/sandbox
	mkdir -p examples/sandbox
	# We need to run the generation command.
	# Since examples/sandbox doesn't have manage.py yet, we can't run it from there.
	# We can use a temporary settings or just point to the project root.
	PYTHONPATH=. DJANGO_SETTINGS_MODULE=claude_on_django.management.commands.claude_sandbox_generate /usr/bin/python3 -c "import django; from django.conf import settings; settings.configure(INSTALLED_APPS=['claude_on_django']); django.setup(); from django.core.management import call_command; call_command('claude_sandbox_generate', path='examples/sandbox')"
	PYTHONPATH=. /usr/bin/python3 examples/sandbox/manage.py claude_swarm_init
	PYTHONPATH=. /usr/bin/python3 examples/sandbox/manage.py makemigrations
	PYTHONPATH=. /usr/bin/python3 examples/sandbox/manage.py migrate

sandbox-run:
	PYTHONPATH=. /usr/bin/python3 scripts/run_swarm.py

sandbox-test:
	PYTHONPATH=. /usr/bin/python3 examples/sandbox/manage.py test app
