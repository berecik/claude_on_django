#!/usr/bin/env bash

python ./setup.py upload

python -m pip install --upgrade build
python -m build

python -m pip install --upgrade twine
python -m twine upload --repository pypi dist/*
