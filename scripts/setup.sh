#!/usr/bin/env bash
# A venv with polyscene (from a local checkout, ../main by default) and these topics.
set -euo pipefail
cd "$(dirname "$0")/.."
POLYSCENE="${POLYSCENE:-../main}"
python3 -m venv venv
venv/bin/pip install -q --upgrade pip
venv/bin/pip install -q -e "$POLYSCENE[asp,compiled,test]"
venv/bin/pip install -q -e ".[test]"
echo "ready: source venv/bin/activate && pytest"
