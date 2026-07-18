"""Breadth as an exchange rate (focal.lp's breadthBonus).

The walkthrough numbers, bare engine: demand borvia->alden prices 14
on a heavy record, demand borvia->cedra 102 on a thin one. The bonus
credits each country the focal ladder ends shifted with at priority
0, so plausibility can veto drama; the legacy lexicographic fact
still outranks everything; outcome pricing outranks the bonus."""

from conftest import CAMEOScenarioGenerator, toy_task, events

RECORD = {('BORVIA', 'ALDEN', '10'): 50, ('BORVIA', 'CEDRA', '10'): 1}


def solve(horizon=2, **attrs):
    task = toy_task(RECORD, extra_facts=['electFocal.'], **attrs)
    task.extra_facts += attrs.pop('facts', [])
    return CAMEOScenarioGenerator.from_task(task, horizon=horizon).outcome(budget=20)


def test_a_modest_bonus_keeps_the_plausible_week():
    # one shift: 14 - 50 = -36 beats two shifts: (14+102) - 100 = 16
    outcome = solve(facts=['breadthBonus(50).'])
    assert events(outcome) == [('demand', ('borvia', 'alden'))]
    assert outcome.surprise == 14 - 50
    assert outcome.probability() == 1.0     # clamped: a bonus-adjusted
                                            # cost is a conviction score


def test_a_rich_bonus_buys_the_wide_week():
    # two shifts: 116 - 400 = -284 beats one: 14 - 200 = -186
    outcome = solve(facts=['breadthBonus(200).'])
    assert len(events(outcome)) == 2
    assert outcome.surprise == 14 + 102 - 400


def test_the_legacy_fact_is_lexicographic_and_wins():
    # maximizeLadderShifts: the wide week at ANY price, and the
    # reported surprise stays the telling's (the breadth level is
    # sliced off, and the bonus stands down — no double counting)
    outcome = solve(facts=['maximizeLadderShifts.', 'breadthBonus(50).'])
    assert len(events(outcome)) == 2
    assert outcome.surprise == 14 + 102


def test_outcome_pricing_outranks_the_bonus():
    # persistence-heavy transitions: any ladder shift costs 200 at
    # priority 1, which no priority-0 bonus can buy back — the rich
    # bonus that bought the wide week above buys nothing here. The
    # solver answers the focal question with a TIE instead (aid
    # gained, ladders untouched): the persistence week, outcome cost
    # 3 (three dyads persisting at 1 each)
    transitions = {'ladder': {'neutral': {'neutral': 96, 'tense': 0,
                                          'hostile': 0, 'in-conflict': 0}}}
    outcome = solve(facts=['breadthBonus(200).'],
                    transition_record=transitions)
    assert all(c[0] != 'shift' for c in outcome.changes)
    assert outcome.surprise == 1 + 1 + 1
