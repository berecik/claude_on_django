#!/usr/bin/env bash
set -e

# Use python3 from the current environment (venv or system)
# If a venv is active, it will use it; otherwise it uses the system python
PYTHON="python3"

# Check if we are in a virtual environment
if [[ -n "$VIRTUAL_ENV" ]]; then
    echo "Using virtual environment: $VIRTUAL_ENV"
    INSTALL_OPTS=""
else
    echo "Not in a virtual environment. Using --user and --break-system-packages (if needed) for system python."
    INSTALL_OPTS="--user --break-system-packages"
fi

# Ensure packaging tools are installed in the current environment
echo "Ensuring packaging tools are available..."
# Check if pip is installed; if not, try to install it using ensurepip
if ! $PYTHON -m pip --version > /dev/null 2>&1; then
    echo "pip not found. Attempting to install with ensurepip..."
    $PYTHON -m ensurepip $INSTALL_OPTS || echo "ensurepip failed. Please install pip manually."
fi
$PYTHON -m pip install --upgrade pip setuptools build twine $INSTALL_OPTS

echo "Cleaning old distributions..."
rm -rf dist/ build/ *.egg-info

echo "Building package..."
$PYTHON -m build

echo "Verifying package with twine..."
$PYTHON -m twine check dist/*

echo "To upload to PyPI, run:"
echo "$PYTHON -m twine upload --repository pypi dist/*"
