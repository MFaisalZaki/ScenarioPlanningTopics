"""The weave map: which parts of a scenario set are the same telling.

Two tellings of one instance that open with the same beats stand in the
same states for as long as they agree — same board, deterministic
effects — so a shared beat-prefix IS a shared stretch of world. The map
under test names every prefix two or more tellings share, and who
shares it.

Against the hops fixture the whole answer is knowable by hand: the
seed plus its three deepest forks are the four walks through the
seed's first hop — deepest-first sweeping takes the walk sharing two
beats, then the two sharing one — so all four share beat 1, they pair
off two-and-two on beat 2, and no two agree to beat 3.
"""

import pytest
from polyscene import ScenarioEngine, beats, graph, shared_prefixes

from conftest import BareHops


def _fork_set(engine, k=3):
    seed = engine.outcome(budget=30, k=1)[0]
    return [seed] + list(engine.forks(seed, budget=30, k=k))


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_the_map_names_every_shared_prefix_and_who_shares_it():
    engine = ScenarioEngine(BareHops(), horizon=4)
    scenarios = _fork_set(engine)
    assert len(scenarios) == 4

    shared = shared_prefixes(scenarios)

    by_depth = {}
    for prefix, members in shared.items():
        assert prefix == beats(scenarios[members[0]])[:len(prefix)]
        by_depth.setdefault(len(prefix), []).append(sorted(members))

    # all four walks share the seed's first hop...
    assert by_depth[1] == [[0, 1, 2, 3]]
    # ...pair off two-and-two on the second...
    assert sorted(map(len, by_depth[2])) == [2, 2]
    # ...and no two agree any further
    assert set(by_depth) == {1, 2}


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_scenarios_with_nothing_in_common_share_nothing():
    engine = ScenarioEngine(BareHops(), horizon=4)
    scenarios = _fork_set(engine, k=10)   # the seed and all seven others
    # a walk opening on the other first hop shares no prefix at all
    elsewhere = next(s for s in scenarios[1:]
                     if beats(s)[:1] != beats(scenarios[0])[:1])

    assert shared_prefixes([scenarios[0], elsewhere]) == {}


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_the_graph_folds_the_trie_back_into_the_diamond():
    # all eight walks: a 23-position trie whose re-converging suffixes
    # — same board, same future — must fold back into the diamond's
    # own eight nodes, every path still exactly one told telling
    engine = ScenarioEngine(BareHops(), horizon=4)
    scenarios = _fork_set(engine, k=10)
    assert len(scenarios) == 8

    nodes = graph(scenarios)
    assert len(nodes) == 8
    # the close is ONE node, told by every walk
    closes = [n for n in nodes if n['told']]
    assert len(closes) == 1
    assert closes[0]['told'] == list(range(8))
    # five joins — d, e, f, g and the close — each met from two pasts
    indeg = {}
    for node in nodes:
        for kid in node['kids'].values():
            indeg[kid] = indeg.get(kid, 0) + 1
    assert sorted(indeg.values()) == [1, 1, 2, 2, 2, 2, 2]
