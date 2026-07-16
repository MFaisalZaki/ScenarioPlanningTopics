"""Unit tests for spread-maximizing selection (asp_diverse._pick_spread):
pure set arithmetic, no solver. The point of the feature: k slots must
not be spent on near-identical stories just because the enumeration
found them first."""

from asp_diverse import ASPDiversePlanner as P


def c(*atoms):
    return {'sig': frozenset(atoms)}


def test_sig_distance_is_jaccard():
    a, b = frozenset({'x', 'y'}), frozenset({'x', 'z'})
    assert P._sig_distance(a, a) == 0.0
    assert P._sig_distance(a, frozenset()) == 1.0
    assert P._sig_distance(frozenset(), frozenset()) == 0.0
    assert abs(P._sig_distance(a, b) - 2 / 3) < 1e-9   # union 3, intersection 1


def test_spread_skips_the_near_duplicate():
    war1 = c('war(x,y)', 'protest(x)')
    war2 = c('war(x,y)', 'crackdown(x)')   # shares the war arc with war1
    calm = c('calm(x,y)', 'ties(y,z)')     # disjoint from both
    picked = P._pick_spread([war1, war2, calm], 2, [])
    # first pick keeps enumeration order; second jumps to the far story
    assert picked == [war1, calm]
    # enumeration order alone would have returned [war1, war2]


def test_spread_measures_against_already_selected():
    anchor = c('war(x,y)')
    near = c('war(x,y)', 'protest(x)')
    far = c('calm(a,b)')
    picked = P._pick_spread([near, far], 1, [anchor])
    assert picked == [far]


def test_ties_break_by_enumeration_order_and_n_caps():
    a = c('a')
    x, y = c('x'), c('y')            # both at distance 1 from a
    assert P._pick_spread([a, x, y], 2, []) == [a, x]
    assert P._pick_spread([a, x, y], 9, []) == [a, x, y]   # n > pool is fine
    assert P._pick_spread([], 3, [a]) == []
