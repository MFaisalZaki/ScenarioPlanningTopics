"""The standing question (defaults.lp), toy-solved end to end.

The README's synthetic week: alden and borvia traded war reports,
cedra talked at everyone. Under the legacy lexicographic breadth the
optimum is the walkthrough's exact five-beat, two-shift story at 654;
under the standing exchange-rate breadth (breadthBonus 50) the
plausible one-shift week wins instead — drama now has a price."""

from conftest import CAMEOScenarioGenerator, toy_task, events

RECORD = {('ALDEN', 'BORVIA', '19'): 40,
          ('ALDEN', 'BORVIA', '13'): 10,
          ('BORVIA', 'ALDEN', '19'): 30,
          ('CEDRA', 'BORVIA', '10'): 20,
          ('CEDRA', 'CEDRA', '06'): 15,
          ('ALDEN', 'CEDRA', '17'): 10}


class DefaultsGenerator(CAMEOScenarioGenerator):
    ENCODINGS = tuple(sorted(set(CAMEOScenarioGenerator.ENCODINGS)
                             | {'defaults.lp'}))


def test_the_standing_question_solves_the_toy_window():
    outcome = DefaultsGenerator.from_task(toy_task(RECORD),
                                          horizon=5).outcome(budget=90)
    assert outcome.focal == 'borvia'
    # breadth is an exchange rate now: one well-supported shift beats
    # the wide week (the -50 bonus is inside the reported cost — a
    # conviction score)
    assert sum(c[0] == 'shift' for c in outcome.changes) == 1
    assert outcome.surprise == 514
    assert 'The week belongs to Borvia.' in outcome.narrate()


def test_the_legacy_question_reproduces_the_walkthrough_week():
    # maximizeLadderShifts (the pre-exchange-rate standing default)
    # outranks the bonus and everything else: the README's two-shift
    # week at exactly 654, pinning the bare-record pricing fallback
    # bit-for-bit
    task = toy_task(RECORD, extra_facts=['maximizeLadderShifts.'])
    outcome = DefaultsGenerator.from_task(task, horizon=5).outcome(budget=120)
    assert sum(c[0] == 'shift' for c in outcome.changes) == 2
    assert outcome.surprise == 654
