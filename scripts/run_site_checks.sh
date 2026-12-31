#!/usr/bin/env bash

# Install the required Playwright browser and build the book, then run the test suite with coverage.
# Usage: bash scripts/run_site_checks.sh

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$ROOT_DIR"

echo "Installing Playwright Chromium browser (safe to rerun)..."
playwright install chromium
jupyter-book build .

echo "Running pytest with coverage..."
PYTEST_ARGS=(
  --cov=tools.check_notebooks
  --cov-report=term-missing
  --log-cli-level=INFO
  "--log-cli-format=%(levelname)s %(message)s"
)
pytest "${PYTEST_ARGS[@]}" "$@"
