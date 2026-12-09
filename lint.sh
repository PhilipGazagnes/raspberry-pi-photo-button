#!/bin/bash
# Lint, sort imports, format and type-check. Must pass before every commit.
# "python -m tool" also finds tools installed system-wide (Raspberry Pi OS).
set -e
PY=.venv/bin/python
$PY -m ruff check . --fix
$PY -m isort .
$PY -m black .
$PY -m mypy .
echo "✅ Lint OK"
