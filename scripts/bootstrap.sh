#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
python3 scripts/check_environment.py
python3 -m unittest discover -s tests/static -p 'test_*.py'
python3 scripts/validate_repository.py
