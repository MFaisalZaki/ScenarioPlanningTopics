"""Judge generated cameo scenarios against a stated expectation.

The incident files know what they are searching for — the realized
world incident, written down as the beats and the closing standings we
expect a predictive telling to carry. This module is the judge: it
reads a scenario's beats (base action + ISO-coded arguments) and its
simulated closing board, and answers at three bars:

  exact     the named action happened between the named parties
  class     an action of the same CAMEO root happened between them —
            attack, strike and offensive are siblings in root 19, and
            the news record itself cannot tell them apart, so neither
            should the bar that decides "predicted"
  terminal  the closing board carries the expected standings (the
            escalation-ladder level of a pair, or a country flag such
            as `reformed`)

A scenario is **predicted** when every required expected beat is
matched at the class bar and every terminal expectation with an
opinion holds; **exact** tightens the beat bar to the named action.
`hit@k` over a scenario set is then: did ANY telling predict it.

Expressibility is checked before anything is scored. The domain has
static gates a telling cannot argue with — `attack` needs adjacency,
`strike` needs a major power — and an expected beat the vocabulary
cannot express at all is reported as a VOCABULARY GAP and excluded
from the scored denominator, never counted as a miss: the failure is
the domain's reach, not the scenario's judgment, and the two must not
be summed. (The reachability rule for war beats is a heuristic mirror
of the domain's static gates, not a proof: it ignores `join-war`,
which needs a standing war and an alliance already on the board.)

Pure matching, importable without the engine. Run directly for the
self-test, or hand it result files written by run.py to re-judge a
finished run after an expectation change without re-solving:

    python validator.py                       # self-test
    python validator.py results/<incident>/<as-of>.json ...
"""

import importlib.util
import json
import sys
from pathlib import Path

# the cameo topic's own news-feed table, loaded by file path so this
# module needs neither the engine nor the topic package installed
_TABLES = Path(__file__).resolve().parent.parent / 'examples' / 'cameo' / 'tables.py'
_spec = importlib.util.spec_from_file_location('cameo_tables', _TABLES)
_tables = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_tables)

ROOT_OF = {action: root for action, (root, _) in _tables.OBSERVABLE.items()}
KIND_OF = {action: kind for action, (_, kind) in _tables.OBSERVABLE.items()}

#: the escalation ladder, worst last; 'neutral' is the absence of the
#: other three, which is how the domain spells it too
LADDER = ('tense', 'hostile', 'in-conflict')


# --- one expected beat against one telling's beats ---------------------

def _parties_match(spec, action, args):
    """Do a beat's arguments carry the expected parties, under the
    action's own envelope kind? Dyadic actions read (actor, target)
    off their first two arguments (either_direction flips it);
    everything else — fronts, domestic events, solo moves — reads the
    actor (or the spec's `country`) by membership."""
    if 'country' in spec:
        return spec['country'] in args
    actor, target = spec['actor'], spec.get('target')
    if KIND_OF.get(action, 'dyadic') == 'dyadic' and target is not None:
        if len(args) < 2:
            return False
        pair = (args[0], args[1])
        return pair == (actor, target) or (
            bool(spec.get('either_direction')) and pair == (target, actor))
    return bool(args) and args[0] == actor and (
        target is None or target in args[1:])


def _beat_matches(spec, beat, bar):
    """One telling beat against one expected beat, at `bar` ('exact'
    or 'class')."""
    action = beat['action']
    if bar == 'exact':
        if action != spec['action']:
            return False
    else:
        want = ROOT_OF.get(spec['action'])
        if want is None or ROOT_OF.get(action) != want:
            return False
    return _parties_match(spec, action, beat['args'])


# --- the closing board -------------------------------------------------

def _terminal_ok(spec, terminal):
    """One terminal expectation against the simulated closing board:
    True / False, or None (no opinion) when the board could not be
    simulated. `terminal` maps fluent name -> list of ISO argument
    tuples that hold at the close."""
    if terminal is None:
        return None
    if 'pair' in spec:
        a, b = spec['pair']
        holds = {level for level in LADDER
                 if any(tuple(t) in {(a, b), (b, a)}
                        for t in terminal.get(level, []))}
        for level in spec['any_of']:
            if level == 'neutral':
                if not holds:
                    return True
            elif level in holds:
                return True
        return False
    country, flag = spec['country'], spec['flag']
    return any(country in tuple(t) for t in terminal.get(flag, []))


# --- expressibility ----------------------------------------------------

def expressibility(expect, traits):
    """[(spec, why-it-cannot-be-told)] for the expected beats the
    domain's vocabulary and static gates cannot express AT THE CLASS
    BAR with this panel's era traits. `traits` carries the grounder's
    filtered view: {'panel': [...], 'adjacent': [[a,b],...],
    'strike_reach': [...]} — era-correct, since the caller builds it
    from an as_of-filtered grounder. (`major_powers` stands in for
    strike_reach on results saved before domain v17 split the two.)"""
    panel = set(traits.get('panel', []))
    adjacent = {frozenset(p) for p in traits.get('adjacent', [])}
    reach = set(traits.get('strike_reach')
                or traits.get('major_powers', []))
    gaps = []
    for spec in expect.get('beats', []):
        parties = [p for p in (spec.get('actor'), spec.get('target'),
                               spec.get('country')) if p]
        root = ROOT_OF.get(spec['action'])
        if root is None:
            gaps.append((spec, f"unknown action {spec['action']!r} — "
                               "not in the domain's news-feed table"))
        elif panel and any(p not in panel for p in parties):
            missing = [p for p in parties if p not in panel]
            gaps.append((spec, f"{', '.join(missing)} not on the panel"))
        elif (root == '19' and spec.get('target')
              and frozenset((spec['actor'], spec['target'])) not in adjacent
              and spec['actor'] not in reach
              and (not spec.get('either_direction')
                   or spec['target'] not in reach)):
            gaps.append((spec, f"no war beat is expressible between "
                               f"{spec['actor']} and {spec['target']}: "
                               "not adjacent, and neither has strike "
                               "reach (attack needs a border, strike "
                               "needs reach)"))
    return gaps


# --- the verdicts ------------------------------------------------------

def validate(scenario, expect, gaps=()):
    """One telling's verdict. `scenario` carries 'beats' ([{'action',
    'args'}, ...], ISO-coded) and 'terminal' (fluent -> arg tuples, or
    None); `gaps` is expressibility()'s finding, excluded from the
    scored denominator."""
    inexpressible = {id(spec) for spec, _ in gaps}
    beats = scenario['beats']

    def judge(spec):
        row = {'spec': spec, 'exact_at': None, 'class_at': None,
               'inexpressible': id(spec) in inexpressible}
        if row['inexpressible']:
            return row
        for bar in ('exact', 'class'):
            hit = next((b.get('beat', i + 1)
                        for i, b in enumerate(beats)
                        if _beat_matches(spec, b, bar)), None)
            row[bar + '_at'] = hit
        return row

    required = [judge(s) for s in expect.get('beats', [])
                if not s.get('optional')]
    optional = [judge(s) for s in expect.get('beats', [])
                if s.get('optional')]
    scored = [r for r in required if not r['inexpressible']]
    terminal = [{'spec': s, 'ok': _terminal_ok(s, scenario.get('terminal'))}
                for s in expect.get('terminal', [])]

    frac = lambda key: (sum(1 for r in scored if r[key] is not None)
                        / len(scored)) if scored else None
    settled = [t['ok'] for t in terminal if t['ok'] is not None]
    verdict = {
        'beat_exact': frac('exact_at'),
        'beat_class': frac('class_at'),
        'required': required, 'optional': optional, 'terminal': terminal,
        'predicted': (all(r['class_at'] is not None for r in scored)
                      and all(settled) and bool(scored or settled)),
        'exact': (all(r['exact_at'] is not None for r in scored)
                  and all(settled) and bool(scored or settled)),
    }
    return verdict


def validate_set(scenarios, expect, traits=None):
    """The run's verdict: every telling judged, and the set-level
    answer — did ANY of the k tellings predict the incident. Returns
    (per-scenario verdicts, summary)."""
    gaps = expressibility(expect, traits or {})
    verdicts = [validate(s, expect, gaps) for s in scenarios]
    hits = [i for i, v in enumerate(verdicts) if v['predicted']]
    exacts = [i for i, v in enumerate(verdicts) if v['exact']]
    summary = {
        'k': len(scenarios),
        'hit_at_k': bool(hits),
        'exact_at_k': bool(exacts),
        'predicted_by': hits,
        'exact_by': exacts,
        'vocabulary_gaps': [{'spec': s, 'why': why} for s, why in gaps],
    }
    return verdicts, summary


# --- re-judging a saved run -------------------------------------------

def rescore(path):
    """Re-judge one result file written by run.py — the file embeds
    everything the judgment needs (beats, terminal boards, the
    expectation, the era traits), so changing an expectation costs a
    re-read, not a re-solve. Rewrites verdicts in place and returns
    the summary."""
    with open(path) as f:
        result = json.load(f)
    verdicts, summary = validate_set(
        result['scenarios'], result['expect'], result.get('traits'))
    for s, v in zip(result['scenarios'], verdicts):
        s['verdict'] = v
    result['summary'] = summary
    with open(path, 'w') as f:
        json.dump(result, f, indent=1)
    return summary


# --- self-test ---------------------------------------------------------

def _self_test():
    expect = {
        'beats': [
            {'action': 'attack', 'actor': 'RUS', 'target': 'UKR'},
            {'action': 'mobilize', 'actor': 'RUS', 'target': 'UKR',
             'optional': True},
        ],
        'terminal': [{'pair': ['RUS', 'UKR'], 'any_of': ['in-conflict']}],
    }
    traits = {'panel': ['RUS', 'UKR', 'USA'],
              'adjacent': [['RUS', 'UKR']], 'major_powers': ['RUS', 'USA']}

    # the invasion told exactly: mobilize then attack, war at the close
    told = {'beats': [{'beat': 1, 'action': 'mobilize', 'args': ['RUS', 'UKR']},
                      {'beat': 2, 'action': 'attack', 'args': ['RUS', 'UKR']}],
            'terminal': {'in-conflict': [['RUS', 'UKR']]}}
    # the same incident at the class bar only: a strike, not an attack
    sibling = {'beats': [{'beat': 1, 'action': 'strike', 'args': ['RUS', 'UKR']}],
               'terminal': {'in-conflict': [['UKR', 'RUS']]}}
    # a thaw: wrong beats, wrong close
    thaw = {'beats': [{'beat': 1, 'action': 'summit', 'args': ['RUS', 'UKR']}],
            'terminal': {'tense': [['RUS', 'UKR']]}}
    # right root, wrong direction
    reversed_ = {'beats': [{'beat': 1, 'action': 'attack', 'args': ['UKR', 'RUS']}],
                 'terminal': {'in-conflict': [['RUS', 'UKR']]}}

    verdicts, summary = validate_set([told, sibling, thaw, reversed_],
                                     expect, traits)
    assert verdicts[0]['exact'] and verdicts[0]['predicted']
    assert verdicts[0]['optional'][0]['exact_at'] == 1
    assert verdicts[1]['predicted'] and not verdicts[1]['exact']
    assert not verdicts[2]['predicted'] and verdicts[2]['beat_class'] == 0.0
    assert not verdicts[3]['predicted']
    assert summary['hit_at_k'] and summary['predicted_by'] == [0, 1]
    assert summary['exact_by'] == [0] and not summary['vocabulary_gaps']

    # a domestic collapse, matched by country membership
    fall = {'beats': [{'beat': 1, 'action': 'protest', 'args': ['SYR', 'SYR']},
                      {'beat': 2, 'action': 'rise-up', 'args': ['SYR', 'SYR']},
                      {'beat': 3, 'action': 'government-falls',
                       'args': ['SYR', 'SYR']}],
            'terminal': {'reformed': [['SYR']]}}
    v, s = validate_set([fall], {
        'beats': [{'action': 'government-falls', 'country': 'SYR'}],
        'terminal': [{'country': 'SYR', 'flag': 'reformed'}]},
        {'panel': ['SYR', 'TUR']})
    assert v[0]['exact'] and s['hit_at_k']

    # an inexpressible war beat is a vocabulary gap, not a miss —
    # the terminal expectation alone then decides (pre-v17 traits:
    # only major_powers, and ISR/IRN have no reach)
    v, s = validate_set([thaw], {
        'beats': [{'action': 'strike', 'actor': 'ISR', 'target': 'IRN'}],
        'terminal': [{'pair': ['ISR', 'IRN'], 'any_of': ['in-conflict']}]},
        {'panel': ['ISR', 'IRN'], 'adjacent': [], 'major_powers': ['USA']})
    assert s['vocabulary_gaps'] and not s['hit_at_k']
    assert v[0]['beat_class'] is None            # nothing scoreable

    # ...and with v17 strike reach the same expectation is expressible
    # and judged: a strike telling now scores
    exchange = {'beats': [{'beat': 1, 'action': 'strike',
                           'args': ['ISR', 'IRN']}],
                'terminal': {'in-conflict': [['IRN', 'ISR']]}}
    v, s = validate_set([exchange], {
        'beats': [{'action': 'strike', 'actor': 'ISR', 'target': 'IRN',
                   'either_direction': True}],
        'terminal': [{'pair': ['ISR', 'IRN'], 'any_of': ['in-conflict']}]},
        {'panel': ['ISR', 'IRN'], 'adjacent': [],
         'major_powers': ['USA'], 'strike_reach': ['USA', 'ISR', 'IRN']})
    assert not s['vocabulary_gaps'] and s['exact_at_k']

    # 'neutral' is the absence of the ladder
    v, _ = validate_set(
        [{'beats': [], 'terminal': {'tense': []}}],
        {'beats': [], 'terminal': [{'pair': ['ARM', 'AZE'],
                                    'any_of': ['neutral', 'tense']}]},
        {'panel': ['ARM', 'AZE']})
    assert v[0]['predicted']

    # an unsimulated board gives no opinion, and beats alone decide
    v, _ = validate_set(
        [{'beats': [{'beat': 1, 'action': 'attack', 'args': ['RUS', 'UKR']}],
          'terminal': None}], expect, traits)
    assert v[0]['terminal'][0]['ok'] is None and v[0]['predicted']

    print('validator self-test: ok')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        for path in sys.argv[1:]:
            summary = rescore(path)
            flag = ('EXACT' if summary['exact_at_k']
                    else 'HIT' if summary['hit_at_k'] else 'MISS')
            print(f'{path}: {flag} (k={summary["k"]}, '
                  f'{len(summary["vocabulary_gaps"])} vocabulary gap(s))')
    else:
        _self_test()
