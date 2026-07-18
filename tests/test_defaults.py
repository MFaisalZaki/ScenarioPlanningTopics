"""The standing configuration (src/encodings/defaults.lp): every
product solve elects the focal country, maximizes breadth and holds
all four narrative shapes — no flags, no task attributes. conftest.py
strips defaults.lp for the rest of the suite; this file puts it back
and checks the full question composes on the toy world."""

import os

from unified_planning.io import PDDLReader

from asp_scenario_generator import CAMEOScenarioGenerator

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
DOMAIN = os.path.join(HERE, 'cameo-v8', 'domain.pddl')
PROBLEM = os.path.join(HERE, 'cameo-v7', 'problem.pddl')


class DefaultsGenerator(CAMEOScenarioGenerator):
    """The shipped encoding set (dedupes, so it holds whether or not
    conftest already stripped defaults.lp from the base class)."""
    ENCODINGS = ('defaults.lp',) + tuple(
        e for e in CAMEOScenarioGenerator.ENCODINGS if e != 'defaults.lp')


def toy_task():
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    task.event_record = {('ALDEN', 'BORVIA', '19'): 40,
                         ('ALDEN', 'BORVIA', '13'): 10,
                         ('BORVIA', 'ALDEN', '19'): 30,
                         ('CEDRA', 'BORVIA', '10'): 20,
                         ('CEDRA', 'CEDRA', '06'): 15,
                         ('ALDEN', 'CEDRA', '17'): 10}
    return task


def test_the_defaults_are_facts_of_the_program():
    """The standing configuration reaches the solver as encoding-level
    facts — no driver emission, no task attributes — and the program
    snapshot is clingo-ready: the horizon constant plus soundness.lp's
    #script main reproduce the multi-shot solve standalone."""
    gen = DefaultsGenerator.from_task(toy_task(), horizon=1)
    assert gen._has_fact('electFocal')
    assert gen._has_fact('maximizeLadderShifts')
    program = gen.lp_program()
    for shape in ('escalation', 'crisis_diplomacy', 'multi_theater', 'plot'):
        assert f'shape("{shape}").' in program
    assert '#const horizon=1.' in program
    assert 'def main(prg):' in program


def test_the_standing_question_solves_the_toy_window():
    """Elected focal, breadth and all four shapes compose: the toy
    window still admits a story, the elected protagonist is reported
    (Scenario.focal) and the focal question carries its net-change
    report."""
    outcome = DefaultsGenerator.from_task(toy_task(), horizon=4).outcome(budget=30)
    assert outcome is not None
    assert outcome.focal
    assert outcome.changes


def test_the_bare_engine_stays_unconstrained():
    """Without defaults.lp (the suite's configuration) nothing elects
    a focal or enforces a shape — the base class the other test files
    exercise really is the bare engine."""
    gen = CAMEOScenarioGenerator.from_task(toy_task(), horizon=1)
    assert 'defaults.lp' not in gen.ENCODINGS
    assert not gen._has_fact('electFocal')
    assert not gen._has_fact('maximizeLadderShifts')
