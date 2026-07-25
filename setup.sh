#!/bin/sh
# venv + polyscene (editable), which pulls clingo, unified-planning and
# ASPPlanner in as dependencies — no separate install step.
# python -m pip (not venv/bin/pip): a copied venv keeps the old absolute
# shebang in its pip script and silently installs into the source venv.
set -e
cd "$(dirname "$0")"
python3 -m venv venv
./venv/bin/python -m pip install --upgrade pip
# this repo IS the package, and the example topics under examples/ are
# developed against the working tree
./venv/bin/python -m pip install -e .
