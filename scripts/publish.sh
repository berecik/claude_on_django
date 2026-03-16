#!/bin/bash
set -e

# build and publish
echo "Publishing project to PyPI..."
hatch publish

echo "Publication complete."
