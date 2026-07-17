"""main.py's auto-estimated artifacts: one estimation per
(end, window) key, cached next to the GDELT day files — stubs and
seeded caches, no network."""

import json

import main as main_mod


def test_auto_utilities_reads_a_seeded_cache(tmp_path, monkeypatch):
    """A cache hit never constructs the estimator."""
    monkeypatch.setattr(main_mod.GdeltGrounder, 'CACHE_DIR', tmp_path)
    seeded = {'default': {'economy': 7}}
    (tmp_path / 'utilities-2026-07-09-7d13w.json').write_text(
        json.dumps(seeded))

    class Exploder:
        def __init__(self, **kw):
            raise AssertionError('estimated despite a cached artifact')

    monkeypatch.setattr(main_mod, 'UtilityEstimator', Exploder)
    assert main_mod.auto_utilities(7, '2026-07-09') == seeded


def test_auto_utilities_estimates_once_then_caches(tmp_path, monkeypatch):
    """A cache miss estimates and writes; the next call reads the
    artifact instead of estimating again."""
    monkeypatch.setattr(main_mod.GdeltGrounder, 'CACHE_DIR', tmp_path)
    constructions = []

    class Fake:
        def __init__(self, **kw):
            constructions.append(kw)

        def estimate(self):
            return self

        def weights(self):
            return {'default': {'economy': 5}}

    monkeypatch.setattr(main_mod, 'UtilityEstimator', Fake)
    first = main_mod.auto_utilities(7, '2026-07-02')
    second = main_mod.auto_utilities(7, '2026-07-02')
    assert first == second == {'default': {'economy': 5}}
    assert len(constructions) == 1      # the second read came from the cache
    assert constructions[0]['as_of'] == '2026-07-02'


def test_auto_transitions_estimates_once_then_caches(tmp_path, monkeypatch):
    monkeypatch.setattr(main_mod.GdeltGrounder, 'CACHE_DIR', tmp_path)
    constructions = []

    class Fake:
        def __init__(self, **kw):
            constructions.append(kw)

        def estimate(self):
            return self

        def record(self):
            return {'ladder': {}, 'ties': {}}

    monkeypatch.setattr(main_mod, 'TransitionEstimator', Fake)
    first = main_mod.auto_transitions(7, '2026-07-02')
    second = main_mod.auto_transitions(7, '2026-07-02')
    assert first == second == {'ladder': {}, 'ties': {}}
    assert len(constructions) == 1