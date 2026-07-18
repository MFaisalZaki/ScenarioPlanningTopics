"""The realism envelope (realism.lp): the record admits, the floor
prunes — nothing is priced into an objective.

The historical base rates enter as dense rootPrior/4 counts; the
encoding blends the window's pair evidence toward them and judges
each beat against the ladder level its pair held at the previous
beat. Without priors the bare per-pair table stands, bit-for-bit.
Hand numbers throughout: 15 scored roots, prior smoothing M+15,
blend ess 10 — see conftest.flat_priors. Tests pin stories with
force_beat and read the verdict off admissibility: story or None."""

from conftest import (CAMEOScenarioGenerator, toy_task, flat_priors,
                      force_beat, events)


def solve(task, horizon=1):
    return CAMEOScenarioGenerator.from_task(task, horizon=horizon).outcome(budget=20)


def test_the_bare_floor_prunes_the_never_observed():
    # a heavily reported pair: 1000 sanction events alden->borvia. A
    # demand on that pair was never among them — (0+1)/(1000+20) ->
    # 301 > 300: out. The same demand on the unreported orientation
    # floors at (0+1)/(0+20) -> 130 and stays admissible: the floor
    # prunes classes the record actively argues against, not classes
    # it merely never saw
    record = {('ALDEN', 'BORVIA', '17'): 1000}
    pruned = toy_task(record, extra_facts=['surpriseMax(300).']
                      + force_beat(1, 'demand', 'alden', 'borvia'))
    assert solve(pruned) is None
    admitted = toy_task(record, extra_facts=['surpriseMax(300).']
                        + force_beat(1, 'demand', 'borvia', 'alden'))
    assert events(solve(admitted)) == [('demand', ('borvia', 'alden'))]


def test_priors_gate_without_any_record():
    # no observed/4 at all: the priors alone draw the envelope.
    # ('10'|neutral) K=99: p0 = (99+1)/(986+15) -> a pure-prior
    # demand beat prices 100 and passes a 200 floor; every other
    # root floors at p0 = 1/1001 -> 300 and is out — forge-ties
    # (applicable at neutral, like demand) has no admissible telling
    priors = flat_priors(**{'10|neutral': 99})
    admitted = toy_task(prior_record=priors,
                        extra_facts=['surpriseMax(200).']
                        + force_beat(1, 'demand'))
    assert events(solve(admitted))[0][0] == 'demand'
    pruned = toy_task(prior_record=priors,
                      extra_facts=['surpriseMax(200).']
                      + force_beat(1, 'forge_ties'))
    assert solve(pruned) is None


def test_beats_are_judged_at_the_level_the_story_reached():
    # beat 1: demand borvia->alden, nearly free on the week's record
    # ((50 + 10*.001)/60 -> 8). Beat 2: threaten alden->borvia on an
    # unobserved pair — pure prior, and the pair stands TENSE after
    # beat 1, so the tense row prices it. With the archive's threat
    # mass at NEUTRAL (tense row floors at 300... here K=9 -> 200),
    # a 150 floor prunes the beat; move the mass to the TENSE row
    # (K=99 -> 100) and the same story passes. Judging at the
    # opening level would decide both cases the other way around
    record = {('BORVIA', 'ALDEN', '10'): 50}
    story = (['surpriseMax(150).']
             + force_beat(1, 'demand', 'borvia', 'alden')
             + force_beat(2, 'threaten', 'alden', 'borvia'))
    pruned = toy_task(record, extra_facts=list(story),
                      prior_record=flat_priors(**{'13|tense': 9,
                                                  '13|neutral': 99}))
    assert solve(pruned, horizon=2) is None
    admitted = toy_task(record, extra_facts=list(story),
                        prior_record=flat_priors(**{'13|tense': 99,
                                                    '13|neutral': 9}))
    evs = events(solve(admitted, horizon=2))
    assert evs[0] == ('demand', ('borvia', 'alden'))
    assert evs[1][0] == 'threaten'


def test_the_pair_history_gate_prunes_what_the_pair_never_does():
    # a well-reported pair (400 archive events) with no demand on
    # record: (0+1)/(400+50) -> 265 > 200, out — however cheap the
    # class prices elsewhere; two stray codings do not acquit
    # ((2+1)/(400+50) -> 218)
    for k in (0, 2):
        task = toy_task(extra_facts=[
            'pairFloor(200).',
            f'pairPrior(constant("borvia"), constant("alden"), "10", {k}).',
            'pairVolume(constant("borvia"), constant("alden"), 400).']
            + force_beat(1, 'demand', 'borvia', 'alden'))
        assert solve(task) is None


def test_the_pair_history_gate_acquits_the_thin_and_the_seen():
    # a thin pair has nothing to refute with ((0+1)/(30+50) -> 190)...
    thin = toy_task(extra_facts=[
        'pairFloor(200).',
        'pairPrior(constant("borvia"), constant("alden"), "10", 0).',
        'pairVolume(constant("borvia"), constant("alden"), 30).']
        + force_beat(1, 'demand', 'borvia', 'alden'))
    assert events(solve(thin)) == [('demand', ('borvia', 'alden'))]
    # ...and a class the pair's record supports sails through
    # ((50+1)/(400+50) -> 95)
    seen = toy_task(extra_facts=[
        'pairFloor(200).',
        'pairPrior(constant("borvia"), constant("alden"), "10", 50).',
        'pairVolume(constant("borvia"), constant("alden"), 400).']
        + force_beat(1, 'demand', 'borvia', 'alden'))
    assert events(solve(seen)) == [('demand', ('borvia', 'alden'))]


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


def test_priors_leave_no_beat_unpriced():
    # dense emission: every scored root gets a row at every level —
    # 15 roots x 5 levels — even the ones the walk never saw
    task = toy_task(prior_record=flat_priors(**{'10|neutral': 99}))
    gen = CAMEOScenarioGenerator.from_task(task, horizon=1)
    assert gen.lp_program.count('rootPrior("') == 15 * 5
    assert 'rootPrior("19", @q("in-conflict"), 0, 986).' in gen.lp_program
