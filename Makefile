VENV_PYTHON := .venv/bin/python3

.PHONY: help install dev-install build test lint clean publish sandbox-init sandbox-run sandbox-test

help:
	@echo "claude-on-django v0.2.0"
	@echo ""
	@echo "Package:"
	@echo "  install       Install the package"
	@echo "  dev-install   Install in editable mode with dev dependencies"
	@echo "  build         Build wheel and sdist with hatch"
	@echo "  publish       Build and publish to PyPI"
	@echo "  clean         Remove build artifacts and sandbox"
	@echo ""
	@echo "Quality:"
	@echo "  test          Run package tests (pytest)"
	@echo "  lint          Run linting (ruff)"
	@echo ""
	@echo "Sandbox:"
	@echo "  sandbox-init  Generate sandbox project, run migrations"
	@echo "  sandbox-test  Run sandbox tests (56 unit + integration)"
	@echo "  sandbox-run   Run swarm verification script"

install:
	$(VENV_PYTHON) -m pip install .

dev-install:
	$(VENV_PYTHON) -m pip install -e ".[dev]"

build:
	hatch build

test:
	$(VENV_PYTHON) -m pytest tests/ -v

lint:
	$(VENV_PYTHON) -m ruff check .

clean:
	rm -rf dist/ build/ *.egg-info .pytest_cache .ruff_cache
	rm -rf examples/sandbox

publish: build
	hatch publish

sandbox-init:
	rm -rf examples/sandbox
	mkdir -p examples/sandbox
	PYTHONPATH=. $(VENV_PYTHON) -c "import django; from django.conf import settings; settings.configure(INSTALLED_APPS=['claude_on_django'], DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}); django.setup(); from django.core.management import call_command; call_command('claude_sandbox_generate', path='examples/sandbox')"
	PYTHONPATH=. $(VENV_PYTHON) examples/sandbox/manage.py claude_swarm_init
	PYTHONPATH=. $(VENV_PYTHON) examples/sandbox/manage.py makemigrations app
	PYTHONPATH=. $(VENV_PYTHON) examples/sandbox/manage.py migrate

sandbox-test:
	PYTHONPATH=. $(VENV_PYTHON) examples/sandbox/manage.py test app -v 2

sandbox-run:
	PYTHONPATH=. $(VENV_PYTHON) scripts/run_swarm.py
