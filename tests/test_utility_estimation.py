"""Revealed-preference units on the grounder: feature deltas
extracted from the live domain, the state-guarded decoder, the
shrinkage logit fit, and the estimation cache — synthetic states and
choices, no network."""

import json
import os

from unified_planning.io import PDDLReader

from gdelt_grounding import GdeltGrounder

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')


def profiles():
    with open(os.path.join(HERE, 'cameo-v12', 'domain.pddl')) as f:
        return GdeltGrounder.action_profiles(
            PDDLReader().parse_problem_string(f.read(), None))


def test_action_profiles_extract_the_initiators_deltas():
    """The mover's own feature deltas, read off the PDDL effects —
    including rival_economy from economy losses of parameters the
    preconditions prove hostile-or-worse with the actor."""
    p = profiles()
    assert p['demand'] == {'tense_dyad': 1}
    assert p['forge-ties'] == {'partners': 1}
    assert p['recover'] == {'economy': 1}
    assert p['deescalate'] == {'tense_dyad': 1, 'hostile_dyad': -1}
    # sanctions also sever the partners tie (the v6 decoupling effect)
    assert p['impose-sanctions'] == {'partners': -1, 'economy': -1,
                                     'rival_economy': -1}
    assert p['attack'] == {'war_dyad': 1, 'hostile_dyad': -1,
                           'partners': -1, 'economy': -2,
                           'rival_economy': -2}
    assert 'protest' not in p          # population moves have no country actor
    assert 'rise-up' not in p


def test_decoder_reads_choices_through_the_state():
    """The CAMEO root names the family, the classified state
    disambiguates: on a hostile non-adjacent dyad with channels,
    root 17 decodes as sanctions and root 08 as de-escalation, while
    root 19 (no skirmish without a border) is skipped. Weights are
    the decodable shares — coverage-normalized."""
    state = ({('ALD', 'BOR'): 'hostile'},
             [('ALD', 'BOR')],          # talks
             [])                        # partners
    counts = {('ALD', 'BOR', '17'): 30,
              ('ALD', 'BOR', '08'): 10,
              ('ALD', 'BOR', '19'): 5}  # undecodable: not adjacent
    observations, skipped = GdeltGrounder.decode_week(state, counts)
    assert skipped == 5
    assert observations == [
        ('ALD', 'deescalate', ['deescalate', 'impose-sanctions'], 0.25),
        ('ALD', 'impose-sanctions', ['deescalate', 'impose-sanctions'], 0.75)]


def test_fit_moves_weights_where_behavior_disagrees_with_the_prior():
    """A country that keeps choosing threats over the de-escalation on
    offer reveals it minds hostility far less than the prior claims:
    its fitted hostile_dyad weight rises toward zero, while a country
    with no observations keeps the prior."""
    class Sticky(GdeltGrounder):
        SHRINK = 0.1

    action_deltas = {'threaten': {'tense_dyad': -1, 'hostile_dyad': 1},
                     'consult': {}}
    prior_ln = {'hostile_dyad': -15 / GdeltGrounder.SCALE}
    observations = [('RUS', 'threaten', ['consult', 'threaten'], 1.0)
                    for _ in range(20)]
    fitted, _ = Sticky.fit(observations, action_deltas, prior_ln)
    assert fitted['RUS']['hostile_dyad'] > -15 / GdeltGrounder.SCALE
    assert 'FIN' not in fitted          # no data: the prior stands


def test_utilities_estimates_once_then_caches(tmp_path, monkeypatch):
    """One estimation per (end, days, weeks) key, cached next to the
    GDELT day files; the second call reads the artifact."""
    monkeypatch.setattr(GdeltGrounder, 'CACHE_DIR', tmp_path)
    walks = []

    def no_windows(countries, weeks, days, as_of):
        walks.append(as_of)
        return iter(())

    monkeypatch.setattr(GdeltGrounder, 'windows', no_windows)
    first = GdeltGrounder.utilities(as_of='2026-07-02')
    second = GdeltGrounder.utilities(as_of='2026-07-02')
    assert first == second
    assert first['default']            # the example-profile prior stands
    assert len(walks) == 1             # the second read came from the cache


def test_utilities_reads_a_seeded_cache(tmp_path, monkeypatch):
    """A cache hit does no estimation work at all — not even the
    domain parse."""
    monkeypatch.setattr(GdeltGrounder, 'CACHE_DIR', tmp_path)
    seeded = {'default': {'economy': 7}}
    (tmp_path / 'utilities-2026-07-09-7d13w.json').write_text(
        json.dumps(seeded))

    def explode(*args, **kw):
        raise AssertionError('estimated despite a cached artifact')

    monkeypatch.setattr(GdeltGrounder, 'windows', explode)
    monkeypatch.setattr(GdeltGrounder, 'action_profiles', explode)
    assert GdeltGrounder.utilities(as_of='2026-07-09') == seeded
