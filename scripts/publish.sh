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
hatch build

echo "Verifying package..."
python3 -m twine check dist/* 2>/dev/null || pip install twine && python3 -m twine check dist/*

# Publish
echo "Publishing to PyPI..."
if [ -n "$PYPI_TOKEN" ]; then
    echo "Using PYPI_TOKEN for authentication..."
    TWINE_USERNAME=__token__ TWINE_PASSWORD="$PYPI_TOKEN" python3 -m twine upload dist/*
else
    echo "PYPI_TOKEN not found. Using hatch publish (may prompt for credentials)..."
    hatch publish
fi

echo "Publication complete."
