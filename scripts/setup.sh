#!/usr/bin/env bash
# A venv with polyscene (from a local checkout, ../main by default) and these topics.
set -euo pipefail
cd "$(dirname "$0")/.."
POLYSCENE="${POLYSCENE:-../main}"
python3 -m venv venv
venv/bin/pip install -q --upgrade pip
venv/bin/pip install -q -e "$POLYSCENE[asp,compiled,test]"
venv/bin/pip install -q -e ".[test]"
# The planner that checks the compiled backend. polyscene has installed its
# requirements (clingo, ASPPlanners). The repository is private.
venv/bin/pip install -q --no-deps "behaviour-planning-asp @ git+https://github.com/MFaisalZaki/pyBehaviourPlanningASP.git@4e6d6a5b203eaa3c76f3c765ea483c53326561f3" \
    || echo "pyBehaviourPlanningASP is not available: the compiled backend's checks are skipped"
echo "ready: source venv/bin/activate && pytest"
