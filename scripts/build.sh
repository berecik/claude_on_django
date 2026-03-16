#!/usr/bin/env bash
set -e

echo "Building claude-on-django..."

# Clean old artifacts
rm -rf dist/ build/ *.egg-info

# Build with hatch
.venv/bin/hatch build

# Verify
ls -l dist/

echo "Build complete."
