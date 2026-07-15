#!/bin/sh
# venv + ASPPlanner (main, from GitHub) + pytest.
# python -m pip (not venv/bin/pip): a copied venv keeps the old absolute
# shebang in its pip script and silently installs into the source venv.
set -e
cd "$(dirname "$0")"
python3 -m venv venv
./venv/bin/python -m pip install --upgrade pip
./venv/bin/python -m pip install "git+https://github.com/MFaisalZaki/ASPPlanner.git" pytest
