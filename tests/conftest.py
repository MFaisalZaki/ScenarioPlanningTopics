import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# the suite exercises the bare engine — each feature enabled by its own
# task attribute, in isolation. The standing configuration facts
# (defaults.lp: elected focal, breadth, all four shapes) are dropped
# here and covered by tests/test_defaults.py instead.
from asp_scenario_generator import CAMEOScenarioGenerator

CAMEOScenarioGenerator.ENCODINGS = tuple(
    e for e in CAMEOScenarioGenerator.ENCODINGS if e != 'defaults.lp')
