"""Anchor tests for the scenario encodings (src/encodings/*.lp).

Everything runs on the static toy problem (alden/borvia/cedra) so the
suite needs no network and stays fast. Each layer gets must-admit and
must-reject checks against properties recomputed in Python from the
extracted plans.
"""

import os
from collections import Counter

import pytest
from unified_planning.io import PDDLReader

from asp_scenario_generator import ASPScenarioGenerator, RawEnumeration
from scenario import Scenario


class FocusStackOnly(ASPScenarioGenerator):
    """Layer-restricted variant for the focus-inertness test (the
    encodings list is a class attribute — variants are subclasses)."""
    SCENARIO_ENCODINGS = ('scenario-core.lp', 'soundness.lp', 'focus.lp')

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
DOMAIN = os.path.join(HERE, 'cameo-v8', 'domain.pddl')
PROBLEM = os.path.join(HERE, 'cameo-v7', 'problem.pddl')

HORIZON = 3
FOCAL = ('alden', 'borvia')

# mirror of soundness.lp's landmark list, in the original vocabulary
LANDMARKS = {'ceasefire', 'negotiate', 'deescalate', 'concede', 'crackdown',
             'demobilize', 'lift-sanctions', 'recover', 'forge-ties',
             'attack', 'strike', 'join-war',
             'impose-sanctions', 'sanction-dependent', 'sanction-supplier'}


@pytest.fixture(scope='module')
def task():
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    task.focal = FOCAL
    return task


@pytest.fixture(scope='module')
def stories(task):
    planner = ASPScenarioGenerator(task, horizon=HORIZON)
    return planner.scenarios(k=2500)


def events(solution):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in solution.plan.actions]


def test_raw_mode_is_plain_plan_enumeration(task):
    planner = RawEnumeration(task, horizon=HORIZON)
    stories = planner.scenarios(k=50)
    assert stories and all(len(s.plan.actions) == HORIZON for s in stories)


def test_stories_are_nonempty_and_may_end_early(stories):
    lengths = Counter(len(s.plan.actions) for s in stories)
    assert 0 not in lengths
    assert set(lengths) <= set(range(1, HORIZON + 1))
    assert any(n < HORIZON for n in lengths), 'no story ended early'


def test_early_endings_are_landmarks(stories):
    for s in stories:
        evs = events(s)
        if len(evs) < HORIZON:
            assert evs[-1][0] in LANDMARKS, f'non-landmark ending: {evs}'


def test_stories_are_connected(stories):
    """Internal consistency: every event shares a participant with the
    story so far (the cameo domain's causal links always pass through a
    shared participant, so this is the observable form of connectivity)."""
    for s in stories:
        evs = events(s)
        cast = set(evs[0][1])
        for base, params in evs[1:]:
            assert cast & set(params), f'unconnected event {base} in {evs}'
            cast |= set(params)


def test_no_vacated_beats(stories):
    """Forward motion: canonical full-erasure pairs never appear
    back-to-back, while ladder-climbing pairs (demand -> threaten, a
    mark survives) remain admissible."""
    climbing_seen = False
    for s in stories:
        evs = events(s)
        for (b1, p1), (b2, p2) in zip(evs, evs[1:]):
            assert not (b1 == 'mobilize' and b2 == 'demobilize'
                        and p2[0] == p1[0]), evs
            assert not (b1 == 'demobilize' and b2 == 'mobilize'
                        and p2[0] == p1[0]), evs
            assert not (b1 == 'consult' and b2 == 'threaten'
                        and set(p2) == set(p1)), evs
            assert not (b1 == 'forge-ties' and b2.startswith(('impose-', 'sanction'))
                        and set(p2[:2]) == set(p1)), evs
            if b1 == 'demand' and b2 == 'threaten' and set(p2) == set(p1):
                climbing_seen = True
    assert climbing_seen, 'ladder climbing (demand -> threaten) wrongly excluded'


def test_no_vacuous_beats(stories):
    """Every beat changes the world: no story repeats a boolean-only
    event whose second occurrence re-establishes what already holds."""
    for s in stories:
        evs = events(s)
        for (b1, p1), (b2, p2) in zip(evs, evs[1:]):
            assert (b1, set(p1)) != ((b2, set(p2))) or b1 in (
                'recover', 'offensive', 'provide-aid'), \
                f'repeated identical event: {evs}'


def test_focus_opening_and_touch(stories):
    focal = {'alden', 'borvia'}
    for s in stories:
        evs = events(s)
        opening = set(evs[0][1]) | {p[:-4] for p in evs[0][1] if p.endswith('-pop')}
        assert opening & focal, f'opening off the focal strand: {evs}'
        assert any(focal <= set(params) for _, params in evs), \
            f'story never touches the focal dyad: {evs}'


def test_focus_is_inert_without_focal_fact():
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)   # no task.focal
    planner = FocusStackOnly(task, horizon=2)
    sols = planner.scenarios(k=200)
    assert sols
    # cedra-only openings are admissible when no focal question is set
    assert any('alden' not in {str(p) for p in s.plan.actions[0].actual_parameters}
               and 'borvia' not in {str(p) for p in s.plan.actions[0].actual_parameters}
               for s in sols)


def test_no_signal_penalties_without_heat_facts(stories):
    """The toy grounding passes no gdeltGold facts, so only structural
    penalties may fire."""
    for s in stories:
        for reason, _, _ in s.penalties:
            assert reason in ('midwar_standdown', 'uphill_aid',
                              'redundant_package', 'enemy_ally_embrace'), \
                s.penalties


def test_uphill_aid_is_priced(stories):
    """borvia aiding richer, non-allied alden must carry the price;
    cedra aiding alden is alliance patronage and must not."""
    seen_priced = False
    for s in stories:
        for t, (base, params) in enumerate(events(s), 1):
            if base != 'provide-aid':
                continue
            priced = any(r == 'uphill_aid' and step == t
                         for r, step, _ in s.penalties)
            if params[0] == 'borvia' and params[1] == 'alden':
                assert priced, f'unpriced uphill aid in {events(s)}'
                seen_priced = True
            if params[0] == 'alden':
                assert not priced, f'downhill aid priced in {events(s)}'
    assert seen_priced, 'sample never showed borvia aiding alden'


def test_signatures_partition_and_project(task):
    """The projected enumeration yields exactly the behaviour classes of
    the full enumeration — one witness per signature."""
    h = 2
    full = ASPScenarioGenerator(task, horizon=h)
    all_sols = full.scenarios(k=None)
    proj = ASPScenarioGenerator(task, horizon=h, project=True,
                             asp_planner=full.planner)
    proj_sols = proj.scenarios(k=None)
    full_sigs = {s.signature for s in all_sols}
    proj_sigs = [s.signature for s in proj_sols]
    assert len(proj_sigs) == len(set(proj_sigs)), 'projected witnesses repeat a class'
    assert set(proj_sigs) == full_sigs
    assert all(s.signature for s in all_sols), 'empty signature'
