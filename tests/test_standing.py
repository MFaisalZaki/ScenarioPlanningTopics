"""The standing question (defaults.lp), toy-solved end to end.

The README's synthetic week: alden and borvia traded war reports,
cedra talked at everyone. The standing question asks for a REALISTIC
week, not a probable one: the solver elects the focal country,
breadth is the one objective (the focal ladder ends shifted with as
many countries as the world admits — two, on a three-country toy),
all four shapes hold, and the floor prunes beats wildly against the
record. No probability rides on what comes back."""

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
    # breadth is lexicographic: the widest admissible week — on three
    # countries the focal ladder ends shifted with both others
    assert sum(c[0] == 'shift' for c in outcome.changes) == 2
    assert outcome.focal is not None
    assert 'belongs to' in outcome.narrate()
    # a scenario carries no probability — deliberately
    assert not hasattr(outcome, 'surprise')
    assert not hasattr(outcome, 'probability')


def test_naming_the_focal_beats_electing_it():
    # a focalCountry fact satisfies the election's exactly-one choice:
    # the story must now move CEDRA's standing, however the breadth
    # falls
    task = toy_task(RECORD,
                    extra_facts=['focalCountry(constant("cedra")).'])
    outcome = DefaultsGenerator.from_task(task, horizon=5).outcome(budget=90)
    assert outcome.focal == 'cedra'
    assert any(c[0] == 'shift' and 'cedra' in (c[1], c[2])
               for c in outcome.changes)
