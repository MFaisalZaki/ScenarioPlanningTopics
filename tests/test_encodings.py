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

from asp_scenario_generator import ASPScenarioGenerator, SurpriseMinimizer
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


def test_pinned_question_binds_every_story(stories):
    """task.focal pins the election: every story answers, opens on, and
    touches the pinned dyad."""
    focal = {'alden', 'borvia'}
    for s in stories:
        assert s.question == FOCAL, f'story answers {s.question}, not the pin'
        evs = events(s)
        opening = set(evs[0][1]) | {p[:-4] for p in evs[0][1] if p.endswith('-pop')}
        assert opening & focal, f'opening off the focal strand: {evs}'
        assert any(focal <= set(params) for _, params in evs), \
            f'story never touches the focal dyad: {evs}'


def test_unpinned_stories_elect_their_own_questions():
    """Without a pin, the question is part of the answer: every story
    elects an askable dyad, opens on it and touches it — and the harvest
    raises more than one question (no tunnel vision)."""
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)   # nothing pinned
    planner = FocusStackOnly(task, horizon=2)
    sols = planner.scenarios(k=400)
    assert sols
    questions = {s.question for s in sols}
    assert None not in questions, 'a story failed to elect its question'
    assert len(questions) >= 2, 'election collapsed to one question'
    for s in sols:
        a, b = s.question
        casts = [{str(p) for p in ai.actual_parameters}
                 | {str(p)[:-4] for p in ai.actual_parameters
                    if str(p).endswith('-pop')}
                 for ai in s.plan.actions]
        assert casts[0] & {a, b}, f'{s.question} story opens off-question'
        assert any({a, b} <= c for c in casts), \
            f'{s.question} story never touches its question'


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


def test_sweep_asks_every_question():
    """The sweep asks every askable question of the grounding — the
    anti-tunnel-vision guarantee a single enumeration cannot give. A
    question may come back with no sound answers (alden-cedra: allied,
    partnered, neutral — nothing can touch that dyad in two beats), and
    that silence is itself a finding."""
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)   # nothing pinned
    planner = FocusStackOnly(task, horizon=2)
    questions = planner.questions()
    # the toy couples all three dyads (borders + the alliance)
    assert len(questions) == 3
    answered = {s.question for s in planner.sweep(k=90)}
    assert answered == {('alden', 'borvia'), ('borvia', 'cedra')}


def test_signatures_and_behaviour_classes_partition(task):
    """Every story carries a non-empty signature and behaviour class,
    and the behaviour classes are the COARSER partition — stance
    changes only, no fine-grained end-state dressing."""
    all_sols = ASPScenarioGenerator(task, horizon=2).scenarios(k=None)
    assert all(s.signature for s in all_sols), 'empty signature'
    assert all(s.behaviour for s in all_sols), 'empty behaviour class'
    n_classes = len({s.behaviour for s in all_sols})
    assert n_classes < len(all_sols)
    assert n_classes <= len({s.signature for s in all_sols})


def test_event_cost_facts_mirror_probability():
    """The compiled weights are -100*log10 of the exact smoothed shares
    probability() multiplies."""
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    task.event_record = {('BORVIA', 'ALDEN', '10'): 30,
                         ('BORVIA', 'ALDEN', '19'): 70}
    facts = Scenario.event_cost_facts(task)
    # demand borvia->alden: share (30+1)/(100+20) -> -100*log10 = 59
    assert 'eventCost("demand", constant("borvia"), constant("alden"), 59).' in facts
    # attack borvia->alden: share (70+1)/(100+20) -> 23
    assert 'eventCost("attack", constant("borvia"), constant("alden"), 23).' in facts
    # unobserved pair falls back to the uniform prior: 1/20 -> 130
    assert 'eventCost("demand", constant("alden"), constant("cedra"), 130).' in facts
    # solo events are keyed on the actor twice
    assert 'eventCost("recover", constant("cedra"), constant("cedra"), 130).' in facts


def test_surprise_floor_prunes_the_absurd():
    """A beat whose event class was never observed on a very heavily
    observed pair dies at the floor; the same beat on an unobserved
    pair survives (the uniform prior is not absurd)."""
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    # heavy record between cedra and borvia, none of it root 06
    task.event_record = {('CEDRA', 'BORVIA', '10'): 3000}
    sols = ASPScenarioGenerator(task, horizon=2).scenarios(k=1500)
    seen = {(base, frozenset(params)) for s in sols for base, params in events(s)}
    assert ('forge-ties', frozenset({'cedra', 'borvia'})) not in seen, \
        'never-observed class on a heavy pair survived the floor'
    assert ('forge-ties', frozenset({'alden', 'borvia'})) in seen, \
        'the floor over-pruned: unobserved pairs must keep the uniform prior'


def test_outlook_ranks_reachable_stance_changes():
    """The outcome-first query: every returned outcome is realized by
    its story (the outcome atom is in the story's signature), the list
    is most-likely-first, and stance changes unreachable in the window
    (anything on the allied, partnered, neutral alden-cedra dyad at
    horizon 2) are absent."""
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    task.event_record = {('BORVIA', 'ALDEN', '10'): 30}
    minimizer = SurpriseMinimizer(task, horizon=2)
    outlook = minimizer.outlook(budget=10.0)
    assert outlook, 'no stance change found reachable'
    for symbol, s in outlook:
        assert str(symbol) in s.signature, 'story does not realize its outcome'
        assert len(s.plan.actions) == 2, 'outlook story shorter than the window'
    surprises = [s.surprise for _, s in outlook]
    assert surprises == sorted(surprises), 'outlook not most-likely-first'
    assert not any('cedra' in str(sym) and 'alden' in str(sym)
                   for sym, _ in outlook), 'unreachable outcome reported'
    # the observed demand stream keeps borvia-alden souring on the board
    assert any('sigShift' in str(sym) and 'alden' in str(sym)
               and 'borvia' in str(sym) and 'tense' in str(sym)
               for sym, _ in outlook), 'the data-supported shift is missing'


def test_best_witness_stays_in_class_and_is_no_worse():
    """The optimizing twin re-tells a sampled story within its exact
    (question, behaviour class) at minimum surprise."""
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    task.focal = FOCAL
    task.event_record = {('BORVIA', 'ALDEN', '10'): 30,
                         ('BORVIA', 'ALDEN', '13'): 10}
    sampled = ASPScenarioGenerator(task, horizon=HORIZON).scenarios(k=300)
    polisher = SurpriseMinimizer(task, horizon=HORIZON)
    for s in sampled[:10]:
        b = polisher.best_witness(s)
        assert b.question == s.question
        assert b.behaviour == s.behaviour, 'witness escaped its class'
        assert b.probability(task.event_record) >= s.probability(task.event_record) - 1e-12
