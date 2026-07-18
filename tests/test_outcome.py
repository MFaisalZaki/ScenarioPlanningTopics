"""Anchor tests for the bare-minimal pipeline: one grounded task in,
the single most plausible sound story out. Runs on the static toy
problem (alden/borvia/cedra) — no network, fast."""

import os
from collections import Counter

from unified_planning.io import PDDLReader

from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
DOMAIN = os.path.join(HERE, 'cameo-v8', 'domain.pddl')
PROBLEM = os.path.join(HERE, 'cameo-v7', 'problem.pddl')


def toy_task(record=None):
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    if record:
        task.event_record = record
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def test_event_cost_facts_encode_the_record():
    """The compiled weights are -100*log10 of the smoothed observed
    shares — the objective the solver sums per beat."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 30,
                     ('BORVIA', 'ALDEN', '19'): 70})
    facts = CAMEOScenarioGenerator.from_task(task, horizon=1)._event_cost_facts(task)
    # demand borvia->alden: share (30+1)/(100+20) -> -100*log10 = 59
    assert 'eventCost("demand", constant("borvia"), constant("alden"), 59).' in facts
    # attack borvia->alden: share (70+1)/(100+20) -> 23
    assert 'eventCost("attack", constant("borvia"), constant("alden"), 23).' in facts
    # unobserved pair falls back to the uniform prior: 1/20 -> 130
    assert 'eventCost("demand", constant("alden"), constant("cedra"), 130).' in facts
    # solo events are keyed on the actor twice
    assert 'eventCost("recover", constant("cedra"), constant("cedra"), 130).' in facts


# resting points a story may end on early — mirror of soundness.lp
LANDMARKS = {'ceasefire', 'negotiate', 'deescalate', 'concede', 'crackdown',
             'demobilize', 'lift-sanctions', 'recover', 'forge-ties',
             'attack', 'strike', 'join-war',
             'impose-sanctions', 'sanction-dependent', 'sanction-supplier',
             'skirmish', 'expel-diplomats', 'arm-ally'}


def test_dump_lp_program_is_the_solved_program():
    """lp_program() is the exact program clingo received: task facts,
    driver facts, the base encoding minus its exactly-one rule, and
    outcome.lp — and dump_lp_program writes the same text."""
    import io

    task = toy_task({('BORVIA', 'ALDEN', '10'): 30})
    task.quiet_cost = 90
    gen = CAMEOScenarioGenerator.from_task(task, horizon=2)
    program = gen.lp_program()
    # driver facts: the record weights and the option fact
    assert 'eventCost("demand", constant("borvia"), constant("alden"), 21).' in program
    assert 'surpriseMax(300).' in program
    assert 'quietCost(90).' in program
    # task facts: a compiled action signature rule
    assert 'action(action(("demand",S,T)))' in program
    # the base encoding rides along minus the exactly-one rule...
    assert '1 <= { occurs(Action,t): action(Action) } <= 1' not in program
    # ...replaced by outcome.lp's at-most-one pacing choice
    assert '{occurs(Action, t) : action(Action)} 1.' in program
    assert '#minimize { W, t : stepCost(t, W) }.' in program

    buf = io.StringIO()
    gen.dump_lp_program(buf)
    assert buf.getvalue() == program


def test_outcome_is_a_sound_story():
    """The outcome is one connected plot within the window; if it ends
    early it ends on a landmark; no identical boolean-only beat
    repeats."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 30})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=4).outcome(budget=20)
    evs = events(outcome)
    assert 1 <= len(evs) <= 4
    if len(evs) < 4:
        assert evs[-1][0] in LANDMARKS, f'non-landmark early ending: {evs}'
    cast = set(evs[0][1])
    for base, params in evs[1:]:
        assert cast & set(params), f'unconnected event {base} in {evs}'
        cast |= set(params)
    for (b1, p1), (b2, p2) in zip(evs, evs[1:]):
        assert (b1, set(p1)) != (b2, set(p2)) or b1 in (
            'recover', 'offensive', 'provide-aid'), f'repeated beat: {evs}'


def test_outcome_settles_early_when_the_data_favors_it():
    """With the record dominated by cedra-borvia cooperation, the most
    plausible story is a single forge-ties beat and then quiet — a
    shorter story multiplies fewer probabilities."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert events(outcome) in ([('forge-ties', ('cedra', 'borvia'))],
                               [('forge-ties', ('borvia', 'cedra'))])
    # share (80+1)/(80+20) -> cost 9 -> probability 10^-0.09
    assert outcome.surprise == 9


def test_outcome_follows_the_data():
    """With a record dominated by borvia's demands and threats against
    alden, the optimal two-beat story is exactly that escalation —
    the objective is the probability, end to end."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 30,
                     ('BORVIA', 'ALDEN', '13'): 20})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert events(outcome) == [('demand', ('borvia', 'alden')),
                               ('threaten', ('borvia', 'alden'))]
    # the solver's cost decodes to the story's likelihood:
    # demand 31/70 (cost 35) * threaten 21/70 (cost 52) -> 10^(-87/100)
    assert outcome.surprise == 87
    assert abs(outcome.probability() - 10 ** -0.87) < 1e-9


def test_quiet_beats_are_priced_when_asked():
    """task.quiet_cost prices the window a story leaves quiet: the
    optimal story is unchanged here, but its surprise now carries the
    two quiet beats — probability = P(events) * P(quiet rest)."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80})
    task.quiet_cost = 50
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert events(outcome) in ([('forge-ties', ('cedra', 'borvia'))],
                               [('forge-ties', ('borvia', 'cedra'))])
    assert outcome.surprise == 9 + 2 * 50   # the story, plus two quiet beats


def test_high_quiet_cost_extends_the_story():
    """When quiet costs more than the uniform prior (130), filling the
    window beats stopping: the same record now yields a full-horizon
    story — forge-ties (9) plus two uniform-prior beats."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80})
    task.quiet_cost = 200
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert len(events(outcome)) == 3
    assert outcome.surprise == 9 + 130 + 130


def test_no_beat_repeats_its_predecessor():
    """Free recover spam was the cheapest way to fill a priced window —
    now the same event twice in a row is out: the story must weave
    something else between the recoveries, and pays for it."""
    task = toy_task({('CEDRA', 'CEDRA', '06'): 9999})
    task.quiet_cost = 200
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    evs = events(outcome)
    assert len(evs) == 3
    assert evs[0] == ('recover', ('cedra',))
    assert evs[2] == ('recover', ('cedra',))
    assert evs[1] != evs[0]
    assert outcome.surprise == 130          # the woven-in beat is the price


def test_no_event_is_told_more_than_twice():
    """At horizon 5 the free recover could still carry three beats in
    alternation — the cap forces the story onto new material: two
    recoveries at most, three full-price beats around them."""
    task = toy_task({('CEDRA', 'CEDRA', '06'): 9999})
    task.quiet_cost = 200
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=5).outcome(budget=20)
    evs = events(outcome)
    assert len(evs) == 5
    assert max(Counter(evs).values()) <= 2
    assert all(a != b for a, b in zip(evs, evs[1:]))
    assert outcome.surprise == 390          # two free recovers + three 130s


def test_focal_forces_the_story_onto_the_focal_country():
    """The globally cheapest story (forge-ties cedra/borvia, surprise 9)
    changes nothing about alden — with alden focal it is off the table
    and the cheapest qualifying story is a single uniform-prior beat
    that moves alden's standing (several tie at 130)."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80})
    task.focal = 'alden'
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert len(events(outcome)) == 1
    assert outcome.surprise == 130          # uniform prior, one beat
    assert outcome.changes
    assert all('alden' in c for c in outcome.changes)


def test_elected_focal_is_the_most_plausible_mover():
    """--focal auto: the solver elects the protagonist. Where forcing
    alden costs the 130 uniform prior (the test above), the election
    is free to pick whoever the record says moves — the forge-ties
    pair — and the story is the cheap détente, credited to one of its
    participants."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80})
    task.elect_focal = True
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert events(outcome) in ([('forge-ties', ('cedra', 'borvia'))],
                               [('forge-ties', ('borvia', 'cedra'))])
    assert outcome.surprise == 9
    assert outcome.focal in ('cedra', 'borvia')
    assert outcome.changes == [('gained', 'partners', 'borvia', 'cedra')]
    assert 'The week belongs to' in outcome.narrate()


def test_focal_report_names_the_ladder_shift():
    """The focal story's report is where the relations stand at the
    end — and the goal defines done: the single demand IS the change,
    no landmark settle required after it."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 30,
                     ('BORVIA', 'ALDEN', '13'): 20})
    task.focal = 'borvia'
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert events(outcome) == [('demand', ('borvia', 'alden'))]
    # share (30+1)/(50+20) -> cost 35
    assert outcome.surprise == 35
    assert outcome.changes == [('shift', 'alden', 'borvia', 'neutral', 'tense')]
    assert 'What changed:' in outcome.narrate()


def test_unjustified_settling_beats_are_gone():
    """The record loves the demand -> consult -> negotiate round trip
    (priced 159), but negotiate walks the ladder back to its opening
    level: its writes are no part of the answer and nothing reads them,
    so no legal focal story contains it — the story is the one
    justified demand."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 50,
                     ('BORVIA', 'ALDEN', '04'): 40,
                     ('BORVIA', 'ALDEN', '05'): 40})
    task.focal = 'alden'
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=5).outcome(budget=20)
    assert events(outcome) == [('demand', ('borvia', 'alden'))]
    # share (50+1)/(130+20) -> cost 47
    assert outcome.surprise == 47
    assert outcome.changes == [('shift', 'alden', 'borvia', 'neutral', 'tense')]


def test_justification_excludes_the_free_rider():
    """A record dominated by cedra/borvia cooperation makes forge-ties
    there cost 0 — the objective cannot price the padding out, but the
    beat changes nothing about alden and supports nothing, so it is
    structurally excluded."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 5000})
    task.focal = 'alden'
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert len(events(outcome)) == 1
    assert all('alden' in c for c in outcome.changes)


def test_enabler_beats_are_justified_through_their_chain():
    """Breadth demands alden's only reachable ladder shift, and on this
    record the cheapest realizer is the condemn chain: protest and
    crackdown change no dyad themselves but each is read by the next
    beat, the aid transfer is itself a focal change standing in as the
    spacer the no-reversal rule demands between protest and crackdown —
    every beat justified, none a landmark."""
    task = toy_task({('BORVIA', 'BORVIA', '14'): 60,
                     ('BORVIA', 'BORVIA', '17'): 60,
                     ('ALDEN', 'BORVIA', '11'): 60,
                     ('BORVIA', 'ALDEN', '07'): 60})
    task.focal = 'alden'
    task.maximize_shifts = True
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=4).outcome(budget=20)
    assert events(outcome) == [
        ('protest', ('borvia-pop', 'borvia')),
        ('provide-aid', ('borvia', 'alden')),
        ('crackdown', ('borvia', 'borvia-pop')),
        ('condemn', ('alden', 'borvia', 'borvia-pop'))]
    assert outcome.surprise == 96           # 36 + 12 + 36 + 12
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'neutral', 'tense'),
        ('dom-gained', 'repressed', 'borvia'),
        ('gained', 'aid', 'borvia', 'alden'),
        ('gained', 'partners', 'alden', 'borvia')]


def test_maximize_shifts_widens_the_story():
    """Breadth outranks probability: plain focal settles for the cheap
    forge-ties (one tie, no ladder movement), but with the objective on
    the story must shift borvia's ladder with BOTH neighbors — two
    demands, however much likelier the détente was."""
    record = {('BORVIA', 'CEDRA', '06'): 80}

    task = toy_task(record)
    task.focal = 'borvia'
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert outcome.changes == [('gained', 'partners', 'borvia', 'cedra')]
    assert outcome.surprise == 9

    task = toy_task(record)
    task.focal = 'borvia'
    task.maximize_shifts = True
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert sorted(events(outcome)) == [('demand', ('borvia', 'alden')),
                                       ('demand', ('borvia', 'cedra'))]
    assert outcome.changes == [('shift', 'alden', 'borvia', 'neutral', 'tense'),
                               ('shift', 'borvia', 'cedra', 'neutral', 'tense')]
    # surprise stays the surprise: the breadth level is dropped from the
    # cost vector. demand b->a 1/20 (130) * demand b->c 1/100 (200)
    assert outcome.surprise == 330


def test_report_changes_reads_the_open_ended_end_state():
    """task.report_changes turns the net-change report on WITHOUT the
    focal constraint: the optimum is the same story as the plain solve,
    but its end-state delta is now readable off the model."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80})
    task.report_changes = True
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert outcome.surprise == 9            # same optimum as the plain solve
    assert outcome.changes == [('gained', 'partners', 'borvia', 'cedra')]


def test_without_focal_the_pipeline_is_unchanged():
    """No focal country, no constraint, no report — the solve is the
    same optimum as before the focal-shift rules existed."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert outcome.surprise == 9            # same optimum as before
    assert outcome.changes == []
    assert 'What changed:' not in outcome.narrate()
