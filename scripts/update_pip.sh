#!/usr/bin/env bash
set -e

# Detect environment
if [[ -n "$VIRTUAL_ENV" ]]; then
    echo "Using virtual environment: $VIRTUAL_ENV"
    INSTALL_OPTS=""
else
    echo "Not in a virtual environment. Using --user for system python."
    INSTALL_OPTS="--user --break-system-packages"
fi

# Ensure pip
if ! python3 -m pip --version > /dev/null 2>&1; then
    echo "pip not found. Installing with ensurepip..."
    python3 -m ensurepip $INSTALL_OPTS || echo "ensurepip failed. Please install pip manually."
fi

# Upgrade tools
echo "Upgrading packaging tools..."
python3 -m pip install --upgrade pip hatch twine $INSTALL_OPTS

echo "Done. To build and publish:"
echo "  hatch build"
echo "  hatch publish"
