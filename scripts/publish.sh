#!/usr/bin/env bash
set -e

# Load .env file if it exists
if [ -f .env ]; then
    echo "Loading .env file..."
    export $(grep -v '^#' .env | xargs)
fi

# Determine Python version and options (similar to update_pip.sh)
PYTHON="python3"
if [[ -n "$VIRTUAL_ENV" ]]; then
    INSTALL_OPTS=""
else
    INSTALL_OPTS="--user --break-system-packages"
fi

# Ensure packaging tools are available
echo "Ensuring packaging tools are available..."
if ! $PYTHON -m pip --version > /dev/null 2>&1; then
    $PYTHON -m ensurepip $INSTALL_OPTS || true
fi
$PYTHON -m pip install --upgrade build twine $INSTALL_OPTS

# Clean and build
echo "Cleaning old distributions..."
rm -rf dist/ build/ *.egg-info

echo "Building package..."
$PYTHON -m build

echo "Verifying package..."
$PYTHON -m twine check dist/*

# Publish
echo "Publishing project to PyPI..."
if [ -n "$PYPI_TOKEN" ]; then
    echo "Using token from .env for authentication..."
    # If using twine (standard with build)
    TWINE_USERNAME=__token__ TWINE_PASSWORD="$PYPI_TOKEN" $PYTHON -m twine upload dist/*
else
    echo "PYPI_TOKEN not found in .env. Falling back to hatch (may prompt for credentials)..."
    hatch publish
fi

echo "Publication complete."
