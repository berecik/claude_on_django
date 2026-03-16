#!/bin/bash
set -e

# build the project
echo "Building project..."
hatch build

# optional: verify the build artifacts
ls -l dist/

echo "Build complete."
