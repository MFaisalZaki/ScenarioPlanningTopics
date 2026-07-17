"""Revealed-preference units: feature deltas extracted from the live
domain, the state-guarded decoder, and the shrinkage logit fit —
synthetic states and choices via UtilityEstimator, no network."""

import os

from utility_stats import UtilityEstimator

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')


def estimator(prior=None):
    """Construction parses the domain (local file) — no network; the
    network only moves on estimate(), which these tests never call."""
    return UtilityEstimator(domain=os.path.join(HERE, 'cameo-v12',
                                                'domain.pddl'),
                            prior=prior)


def test_action_profiles_extract_the_initiators_deltas():
    """The mover's own feature deltas, read off the PDDL effects —
    including rival_economy from economy losses of parameters the
    preconditions prove hostile-or-worse with the actor."""
    p = estimator().profiles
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
    observations, skipped = estimator().decode_week(state, counts)
    assert skipped == 5
    assert observations == [
        ('ALD', 'deescalate', ['deescalate', 'impose-sanctions'], 0.25),
        ('ALD', 'impose-sanctions', ['deescalate', 'impose-sanctions'], 0.75)]


def test_fit_moves_weights_where_behavior_disagrees_with_the_prior():
    """A country that keeps choosing threats over the de-escalation on
    offer reveals it minds hostility far less than the prior claims:
    its fitted hostile_dyad weight rises toward zero, while a country
    with no observations keeps the prior."""
    est = estimator(prior={'hostile_dyad': -15})
    est.SHRINK = 0.1
    est.profiles = {'threaten': {'tense_dyad': -1, 'hostile_dyad': 1},
                    'consult': {}}
    observations = [('RUS', 'threaten', ['consult', 'threaten'], 1.0)
                    for _ in range(20)]
    fitted, global_w = est.fit(observations)
    assert fitted['RUS']['hostile_dyad'] > -15 / est.SCALE
    assert 'FIN' not in fitted          # no data: the prior stands