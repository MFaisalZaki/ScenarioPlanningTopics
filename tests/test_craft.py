"""The braintrust craft pack: generic by construction, and a law with teeth.

Two claims under test. First, GENERICITY: the pack loads over the hops
fixture — a world that answers none of its story-bible vocabulary —
and goes quiet rather than failing or charging; supply one table
(endings, want/need) and exactly that instrument wakes. Second, the
LUCK LAW (Coats' rule 19): an unearned rescue is inadmissible at the
default luck budget, comes back when a run buys it back with
-c luck_budget, and the SAME rescue earned — leaning on a mark the
hero's own beat wrote — passes at budget zero.
"""

import os

import pytest
from polyscene import ScenarioEngine

from conftest import REPO, HopsTopic

CRAFT_DIR = os.path.join(REPO, 'topics', 'braintrust', 'craft')
CRAFT = tuple(os.path.join(CRAFT_DIR, f) for f in
              ('craft-interface.lp', 'craft-tuning.lp',
               'spine.lp', 'fortune.lp', 'hero.lp'))

# the hops goal state, as the compiled term the story-bible tables use
AT_H = 'variable((@q("at"), constant(@q("h"))))'


class CraftHops(HopsTopic):
    """Hops with the whole craft pack loaded and NO story bible: every
    instrument guarded quiet, every telling still admissible."""
    encodings = CRAFT


class FatedCraftHops(CraftHops):
    """...and with a single terminal line injected: the closing law
    (and only it) wakes up."""

    def __init__(self, close='h', **kw):
        super().__init__(**kw)
        self.close = close

    def facts(self, task):
        at = AT_H.replace('"h"', '"%s"' % self.close)
        return 'endingNeed((%s,), %s).' % (at, at)


class BibledHops(FatedCraftHops):
    """...and with want and need declared on the same goal: the
    resolution classifier wakes up too."""

    def facts(self, task):
        return (super().facts(task)
                + ' want(%s). need(%s).' % (AT_H, AT_H))


def test_the_pack_loads_quiet_over_a_bare_world():
    # no bible: no charge fires, no law binds, the world just tells
    engine = ScenarioEngine(CraftHops(), horizon=4)
    stories = engine.outcome(budget=30, k=1)
    assert len(stories) == 1
    assert not any(f in ('spine', 'fortune', 'hero', 'luck')
                   for f, _, _, _ in stories[0].charges)


def test_a_reachable_ending_closes_the_telling():
    engine = ScenarioEngine(FatedCraftHops(close='h'), horizon=4)
    stories = engine.outcome(budget=30, k=1)
    assert len(stories) == 1
    assert any(s.match('endingClosed', 2) for s in stories[0].shown)


def test_a_telling_that_cannot_close_is_not_told():
    # every walk must leave b by beat 2, so no telling holds (at b) at
    # the close: UNSAT, and honestly empty
    engine = ScenarioEngine(FatedCraftHops(close='b'), horizon=4)
    assert len(engine.outcome(budget=30, k=1)) == 0


def test_the_resolution_is_classified():
    # want and need name the same reached goal: the close is sweet
    engine = ScenarioEngine(BibledHops(close='h'), horizon=4)
    stories = engine.outcome(budget=30, k=1)
    assert stories[0].features.get('resolution') == 'sweet'


# --- rule 19: the luck law, on the fable itself ---------------------------
#
# The fable ships two rescues off the sands: the tide's (exogenous,
# nothing the hero did supports it) and the old ferry's (it reads the
# `favour` mark the hero's own mend-the-mooring beat wrote). The law
# admits exactly one of them.

from braintrust import FableTopic  # noqa: E402  (topics/ on path, conftest)


class ProbedFable(FableTopic):
    """The fable, with one schema's telling REQUIRED — a wind-tunnel
    pin small enough to live in the facts channel."""
    PROBE = ''

    def facts(self, task):
        return (super().facts(task) + '''
#program check(t).
craftProbeTold :- query(t), eventName(@q("%s"), _).
:- query(t), not craftProbeTold.
''' % self.PROBE)


class CheatedRescue(ProbedFable):
    PROBE = 'the-tide-lifts-you'


class EarnedRescue(ProbedFable):
    PROBE = 'pull-him-free'


def test_an_unearned_rescue_is_inadmissible():
    engine = ScenarioEngine(CheatedRescue(), horizon=9)
    assert len(engine.outcome(budget=60, k=1)) == 0


def test_the_same_rescue_can_be_bought_back():
    engine = ScenarioEngine(CheatedRescue(), horizon=9,
                            solver_args=['-c', 'luck_budget=6'])
    stories = engine.outcome(budget=60, k=1)
    assert len(stories) == 1
    assert any(f == 'luck' and r.startswith('cheated_rescue')
               for f, r, _, _ in stories[0].charges)


def test_an_earned_rescue_passes_at_luck_zero():
    engine = ScenarioEngine(EarnedRescue(), horizon=9)
    stories = engine.outcome(budget=60, k=1)
    assert len(stories) == 1
    assert not any(f == 'luck' for f, _, _, _ in stories[0].charges)
