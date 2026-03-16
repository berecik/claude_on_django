#!/usr/bin/env bash
set -e

# Load .env file if it exists
if [ -f .env ]; then
    echo "Loading .env file..."
    set -a
    source .env
    set +a
fi

# Clean and build
echo "Cleaning old distributions..."
rm -rf dist/ build/ *.egg-info

echo "Building package..."
.venv/bin/hatch build

echo "Verifying package..."
.venv/bin/python3 -m twine check dist/*

# Publish
echo "Publishing to PyPI..."
if [ -n "$PYPI_TOKEN" ]; then
    echo "Using PYPI_TOKEN for authentication..."
    TWINE_USERNAME=__token__ TWINE_PASSWORD="$PYPI_TOKEN" .venv/bin/python3 -m twine upload dist/*
else
    echo "PYPI_TOKEN not found. Using .venv/bin/hatch publish (may prompt for credentials)..."
    .venv/bin/hatch publish
fi

echo "Publication complete."
