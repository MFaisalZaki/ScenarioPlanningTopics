"""Prior-blended, level-conditioned pricing (plausibility.lp).

The historical base rates enter as dense rootPrior/4 counts; the
encoding blends the window's pair evidence toward them and prices
each beat against the ladder level its pair held at the previous
beat. Without priors, pricing is bit-for-bit the bare record's.
Hand numbers throughout: 14 scored roots, prior smoothing M+14,
blend ess 10 — see conftest.flat_priors."""

from conftest import CAMEOScenarioGenerator, toy_task, flat_priors, events


def test_priors_price_without_any_record():
    # no observed/4 at all: the priors alone price the window.
    # ('10'|neutral) K=99: p0 = (99+1)/(986+14) = .1 -> a pure-prior
    # demand beat costs -100*log10(.1) = 100; every other row floors
    # at p0 = 1/1000 -> 300
    task = toy_task(prior_record=flat_priors(**{'10|neutral': 99}))
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome)[0][0] == 'demand'
    assert outcome.surprise == 100


def test_beats_price_at_the_level_the_story_reached():
    # beat 1: demand borvia->alden, nearly free on the week's record
    # ((50 + 10*.001)/60 -> 8). Beat 2's cheapest follow-up is
    # threaten alden->borvia on an unobserved pair: pure prior — and
    # the pair stands TENSE after beat 1, so the tense row (K=9,
    # p0 = .01 -> 200) prices it, not the cheaper neutral row (K=99,
    # p0 = .1 -> 100). Mispricing at the opening level would read 108
    task = toy_task({('BORVIA', 'ALDEN', '10'): 50},
                    prior_record=flat_priors(**{'13|tense': 9,
                                                '13|neutral': 99}))
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    evs = events(outcome)
    assert evs[0] == ('demand', ('borvia', 'alden'))
    assert evs[1][0] == 'threaten'
    assert outcome.surprise == 8 + 200


def test_no_priors_reduces_to_the_bare_record():
    # without rootPrior facts the old eventCost/4 table stands,
    # bit-for-bit: demand = (30+1)/(50+20) -> 35, threaten -> 52,
    # and no leveled row exists
    task = toy_task({('BORVIA', 'ALDEN', '10'): 30,
                     ('BORVIA', 'ALDEN', '13'): 20})
    gen = CAMEOScenarioGenerator.from_task(task, horizon=1)
    bare = {tuple(str(a) for a in s.symbol.arguments[:3]):
            s.symbol.arguments[3].number
            for s in gen.ctl.symbolic_atoms.by_signature('eventCost', 4)}
    assert bare[('"demand"', 'constant("borvia")', 'constant("alden")')] == 35
    assert bare[('"threaten"', 'constant("borvia")', 'constant("alden")')] == 52
    assert not list(gen.ctl.symbolic_atoms.by_signature('eventCost', 5))
    outcome = gen.outcome(budget=20)
    assert events(outcome)[0][0] == 'demand'
    assert outcome.surprise == 35


def test_priors_leave_no_beat_unpriced():
    # dense emission: every scored root gets a row at every level —
    # 14 roots x 5 levels — even the ones the walk never saw
    task = toy_task(prior_record=flat_priors(**{'10|neutral': 99}))
    gen = CAMEOScenarioGenerator.from_task(task, horizon=1)
    assert gen.lp_program.count('rootPrior("') == 14 * 5
    assert 'rootPrior("19", @q("in-conflict"), 0, 986).' in gen.lp_program
