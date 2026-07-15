#!/bin/sh
# venv + ASPPlanner (numeric-fluents branch, from the sibling checkout) + pytest.
set -e
cd "$(dirname "$0")"
python3 -m venv venv
./venv/bin/pip install --upgrade pip
ASPPLANNER_DIR="$(cd ../ASPPlanner && pwd)"
./venv/bin/pip install "git+file://${ASPPLANNER_DIR}@numeric-fluents" pytest
