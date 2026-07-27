"""What actually happened, for the cameo topic — scored at ROOT level.

`GdeltGrounder.window_frequencies(anchor, days)` and `window_relations()`
already take an arbitrary anchor and never consult `self.as_of` except as
a default, so walking forward from T is the same call with a later date.
The data is there, cached per publish-day, and a forward walk over a warm
cache is free.

WHY THIS ORACLE CANNOT SCORE AT ACTION LEVEL.

GDELT publishes a CAMEO root, and the topic's `tables.OBSERVABLE` maps
54 domain actions onto 15 roots. Inverting that is not a function:

    root 08   12 actions   ceasefire, surrender, concede, concede-demand,
                           deescalate, lift-sanctions, withdraw, demobilize, ...
    root 17    8 actions   impose-sanctions, counter-sanctions, crackdown,
                           crush-uprising, backslide, ...
    root 19    7 actions   attack, strike, offensive, occupy, liberate,
                           join-war, skirmish

**51 of 54 actions (94%) share a root with at least one other**; only
`summit`, `threaten` and `reject-mediation` are uniquely recoverable. So
the record can say "a root-19 material-conflict event occurred between
these two this week" and cannot say whether that was a strike, an
occupation or a skirmish.

Scoring at action level would therefore invent precision the record does
not have — and it would not merely be noisy, it would be WRONG in a
specific direction: a telling that named the right kind of move and the
right pair would be scored a miss for picking the wrong sibling. So
`beat_modes` is `('beat-root', 'beat-family')` and the action-level modes
return "no opinion" rather than a number. The per-topic table in
`analyze` names the mode, so a cameo row is never read as if it meant
what an outbreak row means.

THE SALIENCE THRESHOLD IS THE OTHER LOAD-BEARING CHOICE. GDELT is a
census of news mentions, not of events: between six major countries,
almost every root fires in almost every week at some volume. A record
that admitted all of them would contain nearly every (pair, root) pair
every week, and precision against it would be trivially 1.0 for any
telling at all — including the nulls. So a root counts as having
happened in a week only if it clears BOTH an absolute floor and a share
of that dyad's traffic. Both numbers are FIRST GUESSES, they are the
most consequential tuning in this file, and `--json` reports how many
beats survived so the sensitivity is visible rather than assumed.
"""

from __future__ import annotations

import os
import sys
from datetime import date, timedelta
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import Beat, Oracle, Realized, register

_EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))), 'examples')
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)


#: the relation ladder `window_relations` classifies, calm to worst
LADDER = ('neutral', 'tense', 'hostile', 'in-conflict')

# ----------------------------------------------------------------------
# SALIENCE — the most consequential numbers in this file.
#
# GDELT is a census of news mentions, not of events. Measured on six
# major countries, EVERY dyad-week carries about fifteen active roots and
# the median root holds 3.5% of that pair's traffic: a threshold loose
# enough to admit them all produces a record containing four fifths of
# everything sayable, against which any telling — including a random one
# — scores near 1.0. A first pass at floor=8 and 6% kept 638 of 3394
# observations, and that record could not have discriminated anything.
#
# What the distribution actually shows is a clear dominant mode per
# dyad-week, and it is the true reading: Russia-Ukraine runs 29% root-19
# (material conflict), China-Israel 60% root-04 (consultation) in a week
# it was talking. So "what happened between A and B this week" is the
# thing they MOSTLY did, not everything they did at all.
#
# Hence three tests, all of which must pass:
#   TOP_K       among the two commonest roots for that pair that week —
#               two rather than one because a week is genuinely
#               bimodal often enough to matter (Russia-Ukraine ran 20%
#               fighting and 20% talks in the same week)
#   SHARE       and holding a fifth of the pair's traffic
#   FLOOR       and above an absolute count, which is what keeps a quiet
#               dyad's handful of mentions from reading as an event
#
# All three are FIRST GUESSES. `realized()` reports how many
# observations survived, so the record's density is visible on every run
# rather than assumed — and if a sweep shows the nulls scoring near the
# engine, this block is the first place to look.
# ----------------------------------------------------------------------
#: how many roots per (pair, week) may count as what happened
BEAT_TOP_K = 2
#: an absolute floor on coded events for one (pair, root) in one week
BEAT_FLOOR = 10
#: ...and a share of that pair's total coded traffic that week, per mille
BEAT_SHARE_PERMILLE = 200

#: CAMEO's own cooperative/conflictual split, which is what the topic's
#: `actionSign` reads at action level: roots 01-08 are verbal and
#: material COOPERATION, 09-20 verbal and material CONFLICT. Used for
#: the tonal axes, where the root is enough and the action is not needed.
ROOT_SIGN = {'03': 'neg', '04': 'neg', '05': 'neg', '06': 'neg',
             '07': 'neg', '08': 'neg',
             '10': 'pos', '11': 'pos', '12': 'pos', '13f': 'pos',
             '14': 'pos', '15': 'pos', '16': 'pos', '17': 'pos',
             '19': 'pos'}

#: root -> the coarse family `beat-family` scores on
ROOT_FAMILY = {'03': 'settle', '04': 'settle', '05': 'settle',
               '06': 'aid', '07': 'aid', '08': 'ease',
               '10': 'signal', '11': 'signal', '12': 'signal',
               '13f': 'tighten', '14': 'spread', '15': 'tighten',
               '16': 'tighten', '17': 'tighten', '19': 'force'}

#: axes the record cannot settle, with the reason
UNSCOREABLE = {
    'opening_sign': 'reads the sign of the telling\'s FIRST beat; a week '
                    'of GDELT has no single first event',
    'terminal_sign': 'reads the sign of the telling\'s LAST beat; a week '
                     'of GDELT has no single last event',
    'settlement_mode': 'names which closing move ended the contest, and '
                       'every candidate shares CAMEO root 08 with eleven '
                       'others',
    'third_party_entry': 'distinguishes diplomatic from material from '
                         'combat entry, which root-level data cannot '
                         'separate',
    'protagonist': 'an election over the board, not an event',
    'antagonist': 'an election over the board, not an event',
    'cast_size': 'a property of the telling, not of the record',
    'story_length': 'a property of the telling, not of the record',
    'class_variety': 'a property of the telling, not of the record',
    'dyads_touched': 'a property of the telling, not of the record',
    'relation_kinds': 'a property of the telling, not of the record',
}


def _observable_table():
    """(action -> root, action -> family), from the topic's own table."""
    from cameo.tables import OBSERVABLE

    roots = {action: root for action, (root, _kind) in OBSERVABLE.items()}
    families = {action: ROOT_FAMILY.get(root, 'other')
                for action, root in roots.items()}
    return roots, families


@register
class CameoOracle(Oracle):

    topic = 'cameo'

    #: the record's vocabulary is a CAMEO root, and the domain's is an
    #: action; 94% of the actions share a root, so action-level modes
    #: return "no opinion" rather than a manufactured number
    beat_modes = ('beat-root', 'beat-family')

    def __init__(self, quiet: bool = True):
        self.quiet = quiet
        self._cache: Dict[Tuple, Realized] = {}
        self._grounders: Dict[Tuple, Any] = {}
        self._roots, self._families = _observable_table()

    # --- the reader -------------------------------------------------------

    def _grounder(self, as_of: str, panel: Sequence[str]):
        """One grounder per (as-of, panel), reused across the walk.

        The per-day aggregate cache is keyed by panel, so reusing the
        instance keeps every forward week on the same warm cache.
        """
        key = (as_of, tuple(panel))
        if key not in self._grounders:
            from cameo.grounder import GdeltGrounder
            self._grounders[key] = GdeltGrounder(list(panel), days=7,
                                                 as_of=as_of)
        return self._grounders[key]

    def _name(self, grounder, code: str) -> str:
        try:
            return grounder.pddl_name(code)
        except Exception:                                # noqa: BLE001
            return str(code).lower()

    # --- the record -------------------------------------------------------

    def realized(self, as_of: str, horizon: int,
                 panel: Sequence[str]) -> Realized:
        key = (as_of, horizon, tuple(panel))
        if key in self._cache:
            return self._cache[key]

        grounder = self._grounder(as_of, panel)
        start = date.fromisoformat(as_of)
        record = Realized(topic=self.topic, as_of=as_of, horizon=horizon)

        # --- the beats, week by week --------------------------------------
        raw = kept = 0
        beats: List[Beat] = []
        for step in range(1, horizon + 1):
            anchor = start + timedelta(days=7 * step)
            try:
                counts = grounder.window_frequencies(anchor, 7)
            except Exception as error:                   # noqa: BLE001
                record.gaps.append(
                    f'week {step}: GDELT unreadable ({type(error).__name__}) '
                    f'— no beat derivable')
                continue
            # the denominator for the share test is everything that pair
            # did that week, across ALL roots — including the ones no
            # domain action maps to. Excluding them would inflate every
            # share by the size of the vocabulary gap.
            traffic: Dict[Tuple[str, str], int] = {}
            by_pair: Dict[Tuple[str, str], List[Tuple[int, str]]] = {}
            for (a, b, root), n in counts.items():
                traffic[(a, b)] = traffic.get((a, b), 0) + n
                by_pair.setdefault((a, b), []).append((n, root))
            raw += len(counts)

            for pair, rows in sorted(by_pair.items()):
                total = traffic.get(pair) or 1
                # rank by count, and let only the top few stand as what
                # that pair did this week
                for n, root in sorted(rows, reverse=True)[:BEAT_TOP_K]:
                    if root not in ROOT_FAMILY:
                        # root 13 (plain diplomatic warnings), 01, 02, 09,
                        # 18, 20: real CAMEO roots no domain action maps
                        # to. They still count toward the denominator,
                        # and they still occupy a top-K slot, because a
                        # week whose loudest signal is outside the
                        # domain's vocabulary is a week the domain
                        # cannot describe.
                        continue
                    if n < BEAT_FLOOR:
                        continue
                    if 1000 * n < BEAT_SHARE_PERMILLE * total:
                        continue
                    kept += 1
                    beats.append(Beat(
                        step, f'root-{root}',
                        (self._name(grounder, pair[0]),
                         self._name(grounder, pair[1])),
                        ROOT_FAMILY.get(root, 'other'), 'gdelt', 0.7,
                        root=root))

        seen, deduped = set(), []
        for beat in sorted(beats, key=lambda b: (b.index, b.action, b.args)):
            if (beat.index, beat.action, beat.args) in seen:
                continue
            seen.add((beat.index, beat.action, beat.args))
            deduped.append(beat)
        record.beats = deduped
        record.gaps.append(
            f'salience: {kept} of {raw} (pair, root, week) observations '
            f'survived — top-{BEAT_TOP_K} per pair-week, at least '
            f'{BEAT_FLOOR} events, and at least '
            f'{BEAT_SHARE_PERMILLE}/1000 of that pair\'s weekly traffic. '
            f'All three are first guesses and together they set how easy '
            f'this record is to match: a looser rule admits four fifths '
            f'of everything sayable and scores every telling, including '
            f'the nulls, near 1.0')

        # --- the closing board --------------------------------------------
        ladders = {}
        for step in (0, horizon):
            anchor = start + timedelta(days=7 * step)
            try:
                ladders[step] = grounder.window_relations(anchor)
            except Exception as error:                   # noqa: BLE001
                record.gaps.append(
                    f'week {step}: relation ladder unreadable '
                    f'({type(error).__name__})')
                ladders[step] = ({}, [], [])

        closing_ladder, closing_talks, closing_partners = ladders[horizon]
        record.terminal = {
            'relation': {f'{self._name(grounder, a)}|{self._name(grounder, b)}':
                         rung for (a, b), rung in closing_ladder.items()},
            'talks': {f'{self._name(grounder, a)}|{self._name(grounder, b)}':
                      'talks' for a, b in closing_talks},
        }

        record.features = self._features(grounder, start, horizon,
                                         ladders, record)
        record.unscoreable_axes = sorted(UNSCOREABLE)
        record.gaps += [f'{axis}: {why}' for axis, why in
                        sorted(UNSCOREABLE.items())
                        if axis in ('settlement_mode', 'third_party_entry',
                                    'opening_sign', 'terminal_sign')]
        if not record.beats:
            record.gaps.append(
                'no beat cleared the salience threshold in this window: '
                'either GDELT is missing for these days, or the panel was '
                'quiet enough that nothing was salient')
        self._cache[key] = record
        return record

    def _features(self, grounder, start, horizon, ladders, record):
        """The axes root-level data can settle."""
        coercive = {b.index for b in record.beats
                    if ROOT_SIGN.get(b.root) == 'pos'}
        conciliatory = {b.index for b in record.beats
                        if ROOT_SIGN.get(b.root) == 'neg'}

        # net stance drift over the window: the ladder read at T and at
        # T+h, summed over the pairs the record classifies
        opening_ladder = ladders[0][0]
        closing_ladder = ladders[horizon][0]
        up = down = 0
        for pair, closing in closing_ladder.items():
            opening = opening_ladder.get(pair)
            if opening is None:
                continue
            try:
                delta = LADDER.index(closing) - LADDER.index(opening)
            except ValueError:
                continue
            up += max(0, delta)
            down += max(0, -delta)

        return {
            'coercive_beats': len(coercive),
            'conciliatory_beats': len(conciliatory),
            'net_stance_drift': up - down,
            '_relation_by_pair': {
                f'{self._name(grounder, a)}|{self._name(grounder, b)}': rung
                for (a, b), rung in closing_ladder.items()},
            '_talks': sorted(
                f'{self._name(grounder, a)}|{self._name(grounder, b)}'
                for a, b in ladders[horizon][1]),
            '_partners': sorted(
                f'{self._name(grounder, a)}|{self._name(grounder, b)}'
                for a, b in ladders[horizon][2]),
        }

    # --- protagonist-relative axes ----------------------------------------

    def feature_record(self, ledger: Dict[str, Any],
                       record: Realized) -> Dict[str, Any]:
        """`focal_terminal_relation` is relative to BOTH roles.

        The axis value is `hostile(F, A)` — the focal's standing with the
        antagonist at the close — so the record cannot answer it until a
        telling has named the pair. That is not a weakness of the record:
        the ladder is a fact about the dyad, and which dyad the story was
        about is the telling's claim.
        """
        out = {k: v for k, v in record.features.items()
               if not k.startswith('_')}
        focal = ledger.get('focal')
        antagonists = ledger.get('antagonists') or []
        antagonist = antagonists[0] if antagonists else None
        if not focal or not antagonist:
            return out

        relations = record.features.get('_relation_by_pair') or {}
        talks = set(record.features.get('_talks') or ())
        partners = set(record.features.get('_partners') or ())
        key = '|'.join(sorted((str(focal), str(antagonist))))
        rung = relations.get(key)
        if rung is None:
            return out

        # geopolitics.lp reads the ladder rung, but ALSO reports `talks`
        # and `partners` as terminal relations in their own right, and
        # ranks them above the bare rung. The record is read the same way
        # or the comparison would be against a different question.
        if key in partners:
            value = f'partners({focal}, {antagonist})'
        elif key in talks:
            value = f'talks({focal}, {antagonist})'
        else:
            value = f'{rung.replace("-", "_")}({focal}, {antagonist})'
        # `Scenario._value` respells underscores to dashes on the functor
        out['focal_terminal_relation'] = value.replace('in_conflict',
                                                       'in-conflict')
        return out

    # --- replaying a telling's own closing board --------------------------

    def terminal_of(self, ledger: Dict[str, Any], as_of: str, horizon: int,
                    panel: Sequence[str]) -> Dict[str, Dict[str, str]]:
        """The closing relation ladder a GENERATED telling implies.

        Replayed from the opening ladder by moving the pair one rung per
        escalatory or conciliatory beat — which is coarser than the
        domain's own effects, and deliberately: at root level the record
        cannot distinguish a strike from a skirmish either, so a finer
        replay would be precision on one side of a comparison and not the
        other.
        """
        grounder = self._grounder(as_of, panel)
        start = date.fromisoformat(as_of)
        try:
            opening, talks, _partners = grounder.window_relations(start)
        except Exception:                                # noqa: BLE001
            return {}

        rungs = {'|'.join(sorted((self._name(grounder, a),
                                  self._name(grounder, b)))): rung
                 for (a, b), rung in opening.items()}

        names = set()
        for pair in rungs:
            names.update(pair.split('|'))

        for beat in ledger.get('beats') or []:
            root = self._roots.get(beat['action'])
            sign = ROOT_SIGN.get(root)
            if sign is None:
                continue
            args = [str(a).removesuffix('-pop') for a in (beat.get('args') or ())]
            parties = [a for a in args if a in names]
            if len(parties) < 2:
                continue
            key = '|'.join(sorted(parties[:2]))
            if key not in rungs:
                continue
            index = LADDER.index(rungs[key]) + (1 if sign == 'pos' else -1)
            rungs[key] = LADDER[max(0, min(len(LADDER) - 1, index))]

        return {'relation': rungs}

    def family_of(self, action: str, args: Tuple[str, ...]) -> str:
        return self._families.get(action, 'other')

    def root_of(self, action: str) -> Optional[str]:
        return self._roots.get(action)

    def observable(self, action: str, args: Tuple[str, ...]) -> bool:
        """Every domain action has a root, so every one is observable AT
        ROOT LEVEL — which is the only level this oracle scores at."""
        return action in self._roots

    # --- the climatology null ---------------------------------------------

    def base_rates(self, as_of: str, panel: Sequence[str]):
        """{(action, args): frequency} from GDELT BEFORE T.

        `window_frequencies` at the as-of anchor reads the week ENDING at
        T (the window is half-open backwards), so the null never sees a
        day the board did not.
        """
        grounder = self._grounder(as_of, panel)
        start = date.fromisoformat(as_of)
        try:
            counts = grounder.window_frequencies(start, 7)
        except Exception:                                # noqa: BLE001
            return {}

        by_root: Dict[Tuple[str, str, str], int] = {}
        for (a, b, root), n in counts.items():
            if root in ROOT_FAMILY:
                by_root[(a, b, root)] = by_root.get((a, b, root), 0) + n
        if not by_root:
            return {}

        # a root's frequency is spread evenly over the actions that share
        # it, because the record genuinely cannot say which one it was —
        # the null is as blind here as the oracle is
        siblings: Dict[str, List[str]] = {}
        for action, root in self._roots.items():
            siblings.setdefault(root, []).append(action)

        weights = {}
        for (a, b, root), n in by_root.items():
            family = siblings.get(root) or []
            if not family:
                continue
            args = (self._name(grounder, a), self._name(grounder, b))
            for action in family:
                weights[(action, args)] = n / len(family)
        return weights
