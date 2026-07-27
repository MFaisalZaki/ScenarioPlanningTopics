"""What actually happened, for the macrofin topic — a STATE-ONLY oracle.

`MacrofinGrounder` reads the BIS bulk statistics and two World Bank
series at a chosen QUARTER and classifies an economy onto three ladders.
Its `_at()` reader already takes the quarter as a parameter, so reading
the same panel at T+1 … T+h is the same code with a later `as_of` — and
that is the whole of this oracle.

WHY STATE-ONLY, AND WHAT THAT COSTS.

This topic's realized ACTION stream is not fetchable. The two sources
that carry it — IMF iMaPP (the 17 macroprudential instruments) and
Laeven–Valencia (the systemic crisis catalogue) — are spreadsheets
attached to publications, behind a server that returns 403 to any
programmatic client, and `examples/macrofin/data/` holds neither. What
BIS publishes is levels: a credit-to-GDP gap, a debt-service ratio,
credit to government, a bilateral claims matrix. Levels are state, not
events.

So this oracle answers a narrower question than the outbreak one, and
says so rather than dressing a state comparison up as a beat comparison:

    ANSWERED    did the telling call the CLOSING BOARD right — the
                condition ladder, the funding state, the fiscal space
    NOT ASKED   did the right beats happen in the right order

Most of the domain is therefore unobservable, and the beat modes come
back as "no opinion" rather than as zeros — which is exactly what the
harness's observability rule is for. A handful of ladder MOVES are still
recoverable, because some transitions have only one action in the domain
that produces them (`calm`→`boom` is `loosen-borrower` and nothing
else), and those are emitted as beats with the reasoning recorded.

WITHOUT THE VENDORED SOURCES the record is narrower still, and this is
not a defect of the oracle but the same gap the grounder already
announces: `in-crisis`, `resolved`, `shut-out` and `in-default` are set
ONLY from the crisis catalogue, so with no `laeven-valencia.csv` the
record can never report them. Every rung below them is fully readable.
Drop the file in and the ladder deepens on both sides at once, because
both sides go through the same classifier.
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import Beat, Oracle, Realized, register

_EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))), 'examples')
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)


#: the condition ladder. NOT a total order — `resolved` is where a
#: crisis ends, not a rung above `in-crisis` — so it is a graph of
#: transitions rather than an index, and the beat derivation below reads
#: it as one.
CONDITION = ('calm', 'boom', 'strained', 'in-crisis', 'resolved')
#: the confidence ladder, open to shut. This one IS ordered, and
#: `macrofin.lp` ranks it 0..3.
CONFIDENCE = ('funding-open', 'wary', 'shut-out', 'in-default')
#: the fiscal-space ladder, roomy to none
SPACE = ('space-ample', 'space-tight', 'space-exhausted')

# ----------------------------------------------------------------------
# LADDER TRANSITION -> ACTION.
#
# Only the transitions ONE action in the domain produces are listed. The
# ambiguous ones are deliberately absent and are reported as gaps when
# they occur, because guessing between them would manufacture a beat the
# record cannot support:
#
#   funding-open -> wary    reprice / reprice-calm / reprice-peer  (3)
#   space-ample  -> tight   guarantee-deposits / recapitalize      (2)
#   space-tight  -> exh.    guarantee-deposits-tight /
#                           recapitalize-tight / nationalize       (3)
#
# That is the same non-invertibility that stops the cameo record short,
# arriving here on two ladders out of three rather than on 94% of the
# vocabulary.
# ----------------------------------------------------------------------
CONDITION_MOVES = {
    ('calm', 'boom'): 'loosen-borrower',
    ('boom', 'calm'): 'tighten-borrower',
    ('strained', 'in-crisis'): 'run-on-banks',
    ('in-crisis', 'resolved'): 'resolve-crisis',
    ('boom', 'strained'): 'reprice',
}
CONFIDENCE_MOVES = {
    ('wary', 'shut-out'): 'sudden-stop',
    ('shut-out', 'in-default'): 'cut-off',
    ('wary', 'funding-open'): 'resume-lending',
    ('shut-out', 'wary'): 'restore-access',
}
#: ...and the ones that exist but cannot be told apart
AMBIGUOUS = {
    ('funding-open', 'wary'): ('reprice', 'reprice-calm', 'reprice-peer'),
    ('space-ample', 'space-tight'): ('guarantee-deposits', 'recapitalize'),
    ('space-tight', 'space-exhausted'): ('guarantee-deposits-tight',
                                         'recapitalize-tight', 'nationalize'),
}

FAMILY = {}
for _name in ('reprice', 'reprice-calm', 'reprice-peer', 'sudden-stop',
              'run-on-banks', 'cut-off', 'attack-peg', 'freeze-deposits',
              'impose-controls', 'default-on-debt'):
    FAMILY[_name] = 'tighten'
for _name in ('resume-lending', 'restore-access', 'lift-controls',
              'unfreeze-deposits', 'loosen-borrower', 'cut-rate',
              'exit-program', 'close-swap-line'):
    FAMILY[_name] = 'ease'
for _name in ('tighten-borrower', 'tighten-capital', 'tighten-liquidity',
              'tighten-fx', 'hike-rate', 'release-capital'):
    FAMILY[_name] = 'signal'
for _name in ('provide-liquidity', 'guarantee-deposits',
              'guarantee-deposits-tight', 'recapitalize',
              'recapitalize-tight', 'nationalize', 'intervene-fx',
              'open-swap-line', 'extend-bilateral', 'grant-program',
              'request-program', 'comply-conditionality'):
    FAMILY[_name] = 'aid'
for _name in ('restructure-debt', 'restructure-preemptive', 'honour-debt',
              'resolve-crisis', 'devalue'):
    FAMILY[_name] = 'settle'

#: what the BIS series CAN see: the ladder moves listed above, and
#: nothing else. Deliberately small.
OBSERVABLE = frozenset(CONDITION_MOVES.values()) | frozenset(
    CONFIDENCE_MOVES.values())

#: ...and why each of the rest cannot be seen. Every action of the
#: domain that is not in OBSERVABLE has a line here, so `polybench check`
#: passes only while the exclusion stays auditable.
_NO_IMAPP = ('needs IMF iMaPP, which is a vendored spreadsheet and is '
             'absent from examples/macrofin/data/')
_NO_LV = ('needs Laeven-Valencia crisis dating, which is a vendored '
          'spreadsheet and is absent from examples/macrofin/data/')
_NO_EVENTS = ('BIS publishes levels, not interventions: no fetched series '
              'records this happening')
_AMBIGUOUS = ('the ladder move it produces is produced by other actions '
              'too, so the record cannot tell which one it was')

UNOBSERVABLE_WHY = {
    'reprice-calm': _AMBIGUOUS, 'reprice-peer': _AMBIGUOUS,
    'guarantee-deposits': _AMBIGUOUS, 'recapitalize': _AMBIGUOUS,
    'guarantee-deposits-tight': _AMBIGUOUS,
    'recapitalize-tight': _AMBIGUOUS, 'nationalize': _AMBIGUOUS,
    'tighten-capital': _NO_IMAPP, 'tighten-liquidity': _NO_IMAPP,
    'tighten-fx': _NO_IMAPP, 'release-capital': _NO_IMAPP,
    'attack-peg': _NO_EVENTS, 'devalue': _NO_EVENTS,
    'hike-rate': _NO_EVENTS, 'cut-rate': _NO_EVENTS,
    'intervene-fx': _NO_EVENTS, 'provide-liquidity': _NO_EVENTS,
    'freeze-deposits': _NO_EVENTS, 'unfreeze-deposits': _NO_EVENTS,
    'impose-controls': _NO_EVENTS, 'lift-controls': _NO_EVENTS,
    'open-swap-line': _NO_EVENTS, 'close-swap-line': _NO_EVENTS,
    'extend-bilateral': _NO_EVENTS, 'request-program': _NO_EVENTS,
    'grant-program': _NO_EVENTS, 'comply-conditionality': _NO_EVENTS,
    'exit-program': _NO_EVENTS,
    'restructure-debt': _NO_LV, 'restructure-preemptive': _NO_LV,
    'default-on-debt': _NO_LV, 'honour-debt': _NO_LV,
}

#: axes the record cannot settle, with the reason
UNSCOREABLE = {
    'tightening_beats': 'counts macroprudential authority beats, which '
                        'need IMF iMaPP (not vendored)',
    'loosening_beats': 'counts macroprudential authority beats, which '
                       'need IMF iMaPP (not vendored)',
    'resolution_mode': 'reads how the crisis closed, which BIS levels '
                       'cannot distinguish',
    'backstop_source': 'no fetched source records swap lines, bilateral '
                       'credit or Fund programmes',
    'contagion_reach': 'counts repricing events, and BIS publishes '
                       'levels rather than events',
    'protagonist': 'an election over the board, not an event',
    'antagonist': 'an election over the board, not an event',
    'cast_size': 'a property of the telling, not of the record',
    'story_length': 'a property of the telling, not of the record',
    'class_variety': 'a property of the telling, not of the record',
    'dyads_touched': 'a property of the telling, not of the record',
    'relation_kinds': 'a property of the telling, not of the record',
}

#: the lender every board writes its confidence rung against
#: (`ground()`: `hold(b['confidence'][c], 'creditors', c)`)
MARKET = 'creditors'


def quarter_add(quarter: str, n: int) -> str:
    """`2018-Q2` + 3 -> `2019-Q1`."""
    year, q = int(quarter[:4]), int(quarter[-1])
    total = (year * 4 + (q - 1)) + n
    return f'{total // 4}-Q{total % 4 + 1}'


@register
class MacrofinOracle(Oracle):

    topic = 'macrofin'

    def __init__(self, quiet: bool = True):
        self.quiet = quiet
        self._cache: Dict[Tuple, Realized] = {}
        self._boards: Dict[Tuple, Any] = {}

    # --- reading the panel quarter by quarter -----------------------------

    def _walk(self, as_of: str, horizon: int, panel: Sequence[str]):
        """[(quarter, board)] for quarters T … T+horizon.

        ONE grounder, walked forward by moving its `as_of`. That is not a
        shortcut but the only affordable way to do it: `_bis` memoizes
        each parsed bulk CSV on the instance, and the four of them are
        tens of megabytes, so a fresh grounder per quarter would re-parse
        all of them h+1 times over.
        """
        key = (as_of, horizon, tuple(panel))
        if key in self._boards:
            return self._boards[key]

        from macrofin.grounder import MacrofinGrounder

        reader = MacrofinGrounder(list(panel), as_of=as_of, quiet=self.quiet)
        walk = []
        for step in range(0, horizon + 1):
            reader.as_of = quarter_add(as_of, step)
            walk.append((reader.as_of, reader.board()))
        reader.as_of = as_of
        self._boards[key] = (reader, walk)
        return reader, walk

    # --- the record -------------------------------------------------------

    def realized(self, as_of: str, horizon: int,
                 panel: Sequence[str]) -> Realized:
        key = (as_of, horizon, tuple(panel))
        if key in self._cache:
            return self._cache[key]

        reader, walk = self._walk(as_of, horizon, panel)
        record = Realized(topic=self.topic, as_of=as_of, horizon=horizon)
        name = reader.pddl_name

        beats: List[Beat] = []
        for step in range(1, horizon + 1):
            _before_q, before = walk[step - 1]
            quarter, after = walk[step]
            for code in sorted(after.get('condition') or {}):
                for ladder, table in (('condition', CONDITION_MOVES),
                                      ('confidence', CONFIDENCE_MOVES)):
                    was = (before.get(ladder) or {}).get(code)
                    now = (after.get(ladder) or {}).get(code)
                    if was is None or now is None or was == now:
                        continue
                    action = table.get((was, now))
                    if action:
                        args = ((name(code), MARKET)
                                if ladder == 'confidence' and action in (
                                    'sudden-stop', 'cut-off', 'resume-lending',
                                    'restore-access')
                                else (name(code),))
                        beats.append(Beat(step, action, args,
                                          FAMILY.get(action, 'other'),
                                          f'bis-{ladder}', 0.8))
                    elif (was, now) in AMBIGUOUS:
                        record.gaps.append(
                            f'{quarter}: {name(code)} moved {ladder} '
                            f'{was}->{now}, which '
                            f'{len(AMBIGUOUS[(was, now)])} different actions '
                            f'produce ({", ".join(AMBIGUOUS[(was, now)])}) — '
                            f'no beat emitted')
                    else:
                        record.gaps.append(
                            f'{quarter}: {name(code)} moved {ladder} '
                            f'{was}->{now}, which no single domain action '
                            f'produces — no beat emitted')
                # the fiscal-space ladder is ambiguous in BOTH directions,
                # so it never yields a beat; it is still scored as state
                was = (before.get('space') or {}).get(code)
                now = (after.get('space') or {}).get(code)
                if was and now and was != now and (was, now) in AMBIGUOUS:
                    record.gaps.append(
                        f'{quarter}: {name(code)} moved space {was}->{now}, '
                        f'which {len(AMBIGUOUS[(was, now)])} actions produce '
                        f'— no beat emitted')

        seen, deduped = set(), []
        for beat in sorted(beats, key=lambda b: (b.index, b.action, b.args)):
            if (beat.index, beat.action, beat.args) in seen:
                continue
            seen.add((beat.index, beat.action, beat.args))
            deduped.append(beat)
        record.beats = deduped

        # --- the closing board --------------------------------------------
        _quarter, closing = walk[-1]
        record.terminal = {
            'condition': {name(c): v
                          for c, v in (closing.get('condition') or {}).items()},
            'confidence': {name(c): v
                           for c, v in (closing.get('confidence') or {}).items()},
            'space': {name(c): v
                      for c, v in (closing.get('space') or {}).items()},
        }

        record.features = self._features(reader, walk, horizon)
        record.unscoreable_axes = sorted(UNSCOREABLE)
        record.gaps += [f'{axis}: {why}'
                        for axis, why in sorted(UNSCOREABLE.items())
                        if axis in ('tightening_beats', 'loosening_beats',
                                    'resolution_mode', 'backstop_source')]

        if not (closing.get('condition') or {}):
            record.gaps.append(
                'no BIS series reached this panel at this quarter: the '
                'ladders cannot be read at all')
        if not (reader.DATA_DIR / 'laeven-valencia.csv').exists():
            record.gaps.append(
                'no laeven-valencia.csv: the record can never report '
                'in-crisis, resolved, shut-out or in-default, so a telling '
                'that called a crisis cannot be confirmed by this record '
                '(see examples/macrofin/data/README.md)')
        self._cache[key] = record
        return record

    def _features(self, reader, walk, horizon) -> Dict[str, Any]:
        """The axes BIS levels can settle."""
        name = reader.pddl_name
        up = down = 0
        for step in range(1, horizon + 1):
            before, after = walk[step - 1][1], walk[step][1]
            for code, now in (after.get('confidence') or {}).items():
                was = (before.get('confidence') or {}).get(code)
                if was is None or now is None:
                    continue
                try:
                    delta = CONFIDENCE.index(now) - CONFIDENCE.index(was)
                except ValueError:
                    continue
                up += max(0, delta)
                down += max(0, -delta)

        opening, closing = walk[0][1], walk[-1][1]
        return {
            # macrofin.lp counts a downshift as confidence WORSENING, and
            # `net_confidence_drift` is up-minus-down over the board
            'net_confidence_drift': up - down,
            '_condition_by_country': {name(c): v for c, v
                                      in (closing.get('condition') or {}).items()},
            '_opening_condition_by_country': {name(c): v for c, v
                                              in (opening.get('condition') or {}).items()},
            '_funding_by_country': {name(c): v for c, v
                                    in (closing.get('confidence') or {}).items()},
        }

    # --- protagonist-relative axes ----------------------------------------

    def feature_record(self, ledger: Dict[str, Any],
                       record: Realized) -> Dict[str, Any]:
        out = {k: v for k, v in record.features.items()
               if not k.startswith('_')}
        focal = ledger.get('focal')
        if not focal:
            return out
        condition = record.features.get('_condition_by_country') or {}
        opening = record.features.get('_opening_condition_by_country') or {}
        funding = record.features.get('_funding_by_country') or {}
        if focal in condition:
            out['terminal_condition'] = condition[focal]
        if focal in opening:
            out['opening_condition'] = opening[focal]
        if focal in funding:
            # the axis value NAMES its participants — `wary(turkey,
            # creditors)` — and `Scenario._value` renders the functor
            # with underscores respelled, so `funding_open` reaches the
            # ledger as `funding-open`. The record has to spell it the
            # same way or every comparison fails on punctuation.
            out['terminal_funding_state'] = f'{funding[focal]}({focal}, {MARKET})'
        return out

    # --- replaying a telling's own closing board --------------------------

    def terminal_of(self, ledger: Dict[str, Any], as_of: str, horizon: int,
                    panel: Sequence[str]) -> Dict[str, Dict[str, str]]:
        """The closing ladders a GENERATED telling implies, replayed from
        the opening board with the domain's own effects."""
        reader, walk = self._walk(as_of, horizon, panel)
        name = reader.pddl_name
        opening = walk[0][1]
        condition = {name(c): v
                     for c, v in (opening.get('condition') or {}).items()}
        confidence = {name(c): v
                      for c, v in (opening.get('confidence') or {}).items()}
        space = {name(c): v for c, v in (opening.get('space') or {}).items()}

        # the domain's own effects, read off `domain.pddl` and inverted:
        # action -> the rung it SETS on whichever argument is a country
        sets_condition = {
            'loosen-borrower': 'boom', 'tighten-borrower': 'calm',
            'run-on-banks': 'in-crisis', 'resolve-crisis': 'resolved',
            'reprice': 'strained',
        }
        sets_confidence = {
            'sudden-stop': 'shut-out', 'cut-off': 'in-default',
            'resume-lending': 'funding-open', 'restore-access': 'wary',
            'reprice': 'wary', 'reprice-calm': 'wary', 'reprice-peer': 'wary',
            'restructure-debt': 'shut-out', 'default-on-debt': 'in-default',
        }
        sets_space = {
            'guarantee-deposits': 'space-tight', 'recapitalize': 'space-tight',
            'guarantee-deposits-tight': 'space-exhausted',
            'recapitalize-tight': 'space-exhausted',
            'nationalize': 'space-exhausted',
            'restructure-debt': 'space-tight',
            'restructure-preemptive': 'space-tight',
            'default-on-debt': 'space-tight',
        }

        for beat in ledger.get('beats') or []:
            action = beat['action']
            args = [str(a) for a in (beat.get('args') or ())]
            subject = next((a for a in args if a in condition), None)
            if subject is None:
                continue
            if action in sets_condition:
                condition[subject] = sets_condition[action]
            if action in sets_confidence and subject in confidence:
                confidence[subject] = sets_confidence[action]
            if action in sets_space and subject in space:
                space[subject] = sets_space[action]

        return {'condition': condition, 'confidence': confidence,
                'space': space}

    def family_of(self, action: str, args: Tuple[str, ...]) -> str:
        return FAMILY.get(action, 'other')

    def observable(self, action: str, args: Tuple[str, ...]) -> bool:
        return action in OBSERVABLE

    # --- the climatology null ---------------------------------------------

    def base_rates(self, as_of: str, panel: Sequence[str]):
        """{(action, args): frequency} for the null.

        iMaPP is what would price this from the record; without it the
        topic's own hand-calibrated `ACTION_RATE` stands in, which is
        the same fallback the grounder itself uses and is stated as such.
        A weight there is a RARITY (higher = rarer), so it inverts into a
        frequency.
        """
        from macrofin.tables import ACTION_RATE

        reader, walk = self._walk(as_of, 0, panel)
        stress = (walk[0][1].get('stress') or {})
        total = sum(stress.values()) or 1

        weights = {}
        for action, rarity in ACTION_RATE.items():
            if action not in OBSERVABLE:
                continue
            for code in reader.panel:
                share = stress.get(code, 0) / total
                if share <= 0:
                    continue
                weights[(action, (reader.pddl_name(code),))] = (
                    share * 1.0 / max(1, rarity))
        return weights
