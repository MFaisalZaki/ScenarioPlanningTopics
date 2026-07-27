"""The oracle: what actually happened, and whether a scenario is it.

A scenario is a telling about the window (T, T+h]. To ask whether it
"occurred" you need the same window as the record tells it, in the same
vocabulary — typed beats over the topic's own PDDL actions, the ladders
as they really moved, and the feature axes the run spread on. That is
what an Oracle produces, from the same series the grounder reads, walked
FORWARD from the as-of date instead of backward from it.

    Realized   what the record says: beats, terminal state, features
    Verdict    one scenario against it, scored every way at once

WHY SEVERAL SCORING MODES AND NOT ONE. Exact beat-for-beat agreement is
the wrong bar and a single loose one is unreadable. A scenario that
called the lockdown, the closure and the border seal in the right order
but named the wrong week is not wrong in the way a scenario that called
a thaw is wrong. So every mode is computed for every scenario and
written to the result; the threshold sweep happens at analysis time, and
the report shows the curve rather than one number that hides its own
choice of bar.

    beat-exact    the action AND its arguments occurred
    beat-class    the action occurred, arguments ignored
    beat-family   something of that kind occurred (tighten / ease /
                  spread / recede / aid / signal)
    terminal      the closing ladders match the record's
    feature       the telling's feature vector matches the record's, on
                  the axes the record can actually settle

WHAT AN ORACLE MUST NOT DO is flatter itself. Every derivation that the
record cannot make cleanly is recorded as a `gap`, and a gap makes the
affected axis or beat UNSCOREABLE rather than counted as a miss —
because a miss is a claim about the generator and a gap is a claim about
the data, and conflating them would let a thin source read as a bad
engine.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

#: the coarse families `beat-family` scores on. A topic maps its own
#: action names onto these; the names are deliberately generic, because
#: "the authority tightened something" means the same thing in an
#: epidemic and in a currency crisis.
FAMILIES = ('tighten', 'ease', 'spread', 'recede', 'aid', 'signal',
            'force', 'settle', 'other')


@dataclass(frozen=True)
class Beat:
    """One typed thing that happened, at one beat index.

    `root` is for records whose vocabulary is COARSER than the domain's.
    GDELT publishes a CAMEO root, and 51 of the cameo topic's 54 actions
    share a root with at least one other — root 08 alone covers twelve —
    so the record can say "a root-08 cooperative move happened between
    these two" and cannot say which of the twelve it was. Scoring such a
    record at action level would be inventing precision it does not
    have, so those oracles score at root level and say so.
    """

    index: int                       # 1..horizon
    action: str                      # a PDDL action name of the topic's domain
    args: Tuple[str, ...] = ()
    family: str = 'other'
    source: str = ''                 # which series said so
    confidence: float = 1.0          # 1.0 recorded, <1 inferred
    root: Optional[str] = None       # the record's own coarser class

    def key(self, mode: str):
        if mode == 'beat-exact':
            return (self.action, self.args)
        if mode == 'beat-class':
            return self.action
        if mode == 'beat-root':
            return (self.root, self.args)
        return self.family

    def to_dict(self) -> Dict[str, Any]:
        # `root` must round-trip: a record reloaded without it scores 0
        # in beat-root rather than "no opinion", which reads as the
        # telling having been wrong when nothing was even compared
        return {'beat': self.index, 'action': self.action,
                'args': list(self.args), 'family': self.family,
                'source': self.source, 'confidence': self.confidence,
                'root': self.root}


@dataclass
class Realized:
    """The record's own telling of (T, T+h]."""

    topic: str
    as_of: str
    horizon: int
    beats: List[Beat] = field(default_factory=list)
    #: the closing state, as {ladder: {subject: rung}}
    terminal: Dict[str, Dict[str, str]] = field(default_factory=dict)
    #: the record's own feature vector, on the axes it can settle
    features: Dict[str, Any] = field(default_factory=dict)
    #: axes this record CANNOT settle — excluded from the feature score
    #: rather than counted against the generator
    unscoreable_axes: List[str] = field(default_factory=list)
    #: every derivation the record could not make cleanly
    gaps: List[str] = field(default_factory=list)

    @property
    def empty(self) -> bool:
        """A window the record says nothing about. Scoring against it
        would be scoring against silence, so the runner records the cell
        as NO-RECORD instead of as a miss."""
        return not self.beats and not self.terminal and not self.features

    def to_dict(self) -> Dict[str, Any]:
        return {'topic': self.topic, 'as-of': self.as_of,
                'horizon': self.horizon,
                'beats': [b.to_dict() for b in self.beats],
                'terminal': self.terminal, 'features': self.features,
                'unscoreable-axes': list(self.unscoreable_axes),
                'gaps': list(self.gaps)}

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> 'Realized':
        """Rebuild a record from a result file.

        Every cell writes the record it was scored against, which is what
        lets `polybench rescore` fix an oracle and re-judge a finished
        sweep without re-solving a single cell — the expensive half of a
        backtest is the generation, and it does not have to be repeated
        to change one's mind about what counts as a hit.
        """
        return cls(
            topic=payload.get('topic', ''),
            as_of=payload.get('as-of', ''),
            horizon=int(payload.get('horizon') or 0),
            beats=[Beat(index=int(b.get('beat') or 0),
                        action=b.get('action', ''),
                        args=tuple(b.get('args') or ()),
                        family=b.get('family', 'other'),
                        source=b.get('source', ''),
                        confidence=float(b.get('confidence') or 1.0),
                        root=b.get('root'))
                   for b in payload.get('beats') or []],
            terminal=payload.get('terminal') or {},
            features=payload.get('features') or {},
            unscoreable_axes=list(payload.get('unscoreable-axes') or []),
            gaps=list(payload.get('gaps') or []))


# ----------------------------------------------------------------------
# Scoring
# ----------------------------------------------------------------------

def _multiset_coverage(told: Sequence, happened: Sequence) -> float:
    """What fraction of the telling the record contains, as multisets.

    PRECISION, not recall, and deliberately: a horizon-6 telling is not
    wrong for failing to mention everything a busy six weeks contained.
    It is wrong for asserting things that did not happen. Recall is
    reported separately (`_recall`) so a telling that gets three beats
    right out of forty realized ones cannot pass as a full account.
    """
    if not told:
        return 0.0
    pool = list(happened)
    hits = 0
    for item in told:
        if item in pool:
            pool.remove(item)
            hits += 1
    return hits / len(told)


def _recall(told: Sequence, happened: Sequence) -> float:
    if not happened:
        return 0.0
    return _multiset_coverage(happened, told)


def _lcs(a: Sequence, b: Sequence) -> int:
    """Longest common subsequence length — the order-respecting count."""
    if not a or not b:
        return 0
    previous = [0] * (len(b) + 1)
    for x in a:
        current = [0]
        for j, y in enumerate(b):
            current.append(previous[j] + 1 if x == y
                           else max(current[j], previous[j + 1]))
        previous = current
    return previous[-1]


@dataclass
class Verdict:
    """One scenario against the record, scored every way at once."""

    scores: Dict[str, float] = field(default_factory=dict)
    ordered: Dict[str, float] = field(default_factory=dict)
    recall: Dict[str, float] = field(default_factory=dict)
    detail: Dict[str, Any] = field(default_factory=dict)

    def occurred(self, mode: str, threshold: float) -> Optional[bool]:
        """None when the record has no opinion — a telling made entirely
        of beats the sources cannot see is neither a hit nor a miss."""
        value = self.scores.get(mode)
        return None if value is None else value >= threshold

    def to_dict(self) -> Dict[str, Any]:
        return {'scores': self.scores, 'ordered': self.ordered,
                'recall': self.recall, 'detail': self.detail}


def score(scenario_ledger: Dict[str, Any], realized: Realized,
          family_of=None, axes: Sequence[str] = (),
          record_features: Optional[Dict[str, Any]] = None,
          observable=None, root_of=None,
          beat_modes: Sequence[str] = ()) -> Verdict:
    """Score one scenario's ledger against the record.

    `scenario_ledger` is what `Scenario.ledger()` returns — the beats
    with their actions and arguments — so scoring never needs the solver,
    the model, or polyscene itself. That is what lets `analyze` re-score
    a finished sweep under a different bar without re-running a cell.

    `record_features` is the record's vector AS IT APPLIES to this
    telling: three of the outbreak axes are protagonist-relative, and
    the record has a rung for every country rather than an opinion about
    whose story it was. Resolving them against the telling's own elected
    focal is what keeps the comparison fair.
    """
    family_of = family_of or (lambda action, args: 'other')
    observable = observable or (lambda action, args: True)
    root_of = root_of or (lambda action: None)
    beat_modes = tuple(beat_modes or ('beat-exact', 'beat-class', 'beat-family'))
    told = [Beat(index=b['beat'], action=b['action'],
                 args=tuple(b.get('args') or ()),
                 family=family_of(b['action'], tuple(b.get('args') or ())),
                 root=root_of(b['action']))
            for b in scenario_ledger.get('beats') or []]

    # ------------------------------------------------------------------
    # A BEAT THE RECORD CANNOT SEE IS NOT A WRONG BEAT.
    #
    # The sources behind an oracle observe some of the domain and not the
    # rest: OxCGRT records policy, a case series records the epidemic,
    # and NOTHING fetched records a WHO mission or a bilateral
    # consignment. A telling built largely out of those is not thereby
    # inaccurate — it is unobserved, which is a fact about the data.
    #
    # Scoring them as misses is not a small unfairness, it inverts the
    # result: the null models draw from the record's own visible
    # vocabulary and are therefore 100% observable by construction, while
    # the engine spends its best beats on the aid and coordination story
    # the record is blind to. Left uncorrected, the harness would report
    # that chance beats the engine and the conclusion would be an
    # artefact of the instrument.
    #
    # So the precision denominator is the OBSERVABLE beats only, and how
    # much of the telling that was is recorded beside the score.
    # ------------------------------------------------------------------
    visible = [b for b in told if observable(b.action, b.args)]
    hidden = [b for b in told if not observable(b.action, b.args)]

    verdict = Verdict()
    verdict.detail['beats-told'] = len(told)
    verdict.detail['beats-observable'] = len(visible)
    verdict.detail['beats-unobservable'] = len(hidden)
    verdict.detail['unobservable-actions'] = sorted({b.action for b in hidden})
    verdict.detail['observable-fraction'] = (
        len(visible) / len(told) if told else 0.0)

    for mode in ('beat-exact', 'beat-class', 'beat-root', 'beat-family'):
        # a mode this oracle's record cannot express is `None`, not zero:
        # GDELT publishes a CAMEO root, so asking it whether the telling
        # named the right ACTION is a question it has no way to answer,
        # and answering 0.0 would read as "it named the wrong one"
        if mode not in beat_modes:
            verdict.scores[mode] = None
            verdict.ordered[mode] = None
            verdict.recall[mode] = None
            continue
        mine = [b.key(mode) for b in visible]
        theirs = [b.key(mode) for b in realized.beats]
        # no observable beat at all: the record has no opinion on this
        # telling, and `None` says so rather than claiming a zero
        verdict.scores[mode] = (_multiset_coverage(mine, theirs)
                                if mine else None)
        verdict.ordered[mode] = (_lcs(mine, theirs) / len(mine)) if mine else None
        verdict.recall[mode] = _recall(mine, theirs) if mine else None

    # --- terminal state -------------------------------------------------
    # The ladders at the close, compared only where the record HAS a rung:
    # a ladder the series could not settle is absent from `terminal`, and
    # absent means unscoreable, not wrong.
    told_terminal = scenario_ledger.get('terminal') or {}
    checked = matched = 0
    misses = []
    for ladder, subjects in (realized.terminal or {}).items():
        mine = told_terminal.get(ladder) or {}
        for subject, rung in subjects.items():
            if subject not in mine:
                continue
            checked += 1
            if str(mine[subject]) == str(rung):
                matched += 1
            else:
                misses.append(f'{ladder}:{subject} told {mine[subject]}, '
                              f'record {rung}')
    # nothing comparable: the telling implied no closing board, or the
    # record settled no ladder. Not a zero — no opinion.
    verdict.scores['terminal'] = (matched / checked) if checked else None
    verdict.detail['terminal-checked'] = checked
    verdict.detail['terminal-misses'] = misses[:20]

    # --- feature vector -------------------------------------------------
    # Only the axes the run actually spread on AND the record can settle.
    told_features = scenario_ledger.get('features') or {}
    theirs = (realized.features if record_features is None
              else record_features)
    usable = [a for a in (axes or theirs)
              if a in theirs and a not in realized.unscoreable_axes
              and not a.startswith('_')]
    # A telling that carries NO feature vector at all has not got the
    # axes wrong — it never made a claim about them. The `base-rate`
    # null is exactly this: it draws beats and emits no vector, so
    # scoring it zero would read as a measured loss where there was no
    # contest. Same principle as the observability correction above.
    if not told_features:
        usable = []
    hits = [a for a in usable
            if str(told_features.get(a)) == str(theirs.get(a))]
    verdict.scores['feature'] = (len(hits) / len(usable)) if usable else None
    verdict.detail['feature-axes-checked'] = usable
    verdict.detail['feature-axes-hit'] = hits
    verdict.detail['feature-told'] = {a: told_features.get(a) for a in usable}
    verdict.detail['feature-record'] = {a: theirs.get(a) for a in usable}
    return verdict


# ----------------------------------------------------------------------
# Registry
# ----------------------------------------------------------------------

class Oracle:
    """What a topic must supply to be backtestable."""

    #: the topic name this oracle answers for
    topic = ''

    def realized(self, as_of: str, horizon: int,
                 panel: Sequence[str]) -> Realized:
        """The record's telling of (as_of, as_of + horizon beats]."""
        raise NotImplementedError

    def family_of(self, action: str, args: Tuple[str, ...]) -> str:
        """One of FAMILIES, for the coarse score."""
        return 'other'

    #: the beat modes this oracle's record can express. An oracle whose
    #: sources are coarser than the domain overrides this — scoring in a
    #: mode the record cannot express manufactures precision.
    beat_modes: Tuple[str, ...] = ('beat-exact', 'beat-class', 'beat-family')

    def root_of(self, action: str) -> Optional[str]:
        """The record's own coarser class for a domain action, if its
        vocabulary is coarser than the domain's. `None` where they
        match, which is the ordinary case."""
        return None

    def observable(self, action: str, args: Tuple[str, ...]) -> bool:
        """Could the sources behind this oracle SEE a beat like this?

        Not "did it happen" — whether the record is in a position to say.
        A domain action no fetched series records (a WHO mission, a
        bilateral consignment) is unobservable, and a telling that
        asserts one is neither confirmed nor refuted by this record.

        Getting this wrong in the permissive direction inverts the whole
        result, because the null models draw from the record's own
        visible vocabulary and are therefore fully observable by
        construction.
        """
        return True

    def base_rates(self, as_of: str,
                   panel: Sequence[str]) -> Dict[Tuple[str, Tuple[str, ...]], float]:
        """{(action, args): frequency} from the record BEFORE `as_of`.

        The climatology null draws from this. It must read the same
        window the board was built from and no later, or the baseline
        would be peeking at the answer.
        """
        return {}

    def feature_record(self, scenario_ledger: Dict[str, Any],
                       realized: Realized) -> Dict[str, Any]:
        """The record's feature vector as it applies to ONE telling.

        Axes that are protagonist-relative are resolved here against the
        telling's own elected focal; everything else passes through.
        """
        return {k: v for k, v in realized.features.items()
                if not k.startswith('_')}

    def terminal_of(self, scenario_ledger: Dict[str, Any],
                    as_of: str, horizon: int,
                    panel: Sequence[str]) -> Dict[str, Dict[str, str]]:
        """The closing ladders a GENERATED telling implies.

        A ledger records beats, not states, so the closing board is
        replayed from the opening one by applying each beat's ladder
        move — which is why every oracle also owns the ladder algebra.
        """
        return {}


_REGISTRY: Dict[str, Any] = {}


def register(cls):
    _REGISTRY[cls.topic] = cls
    return cls


def get(topic: str) -> Oracle:
    """The oracle for a topic. Imports lazily so a harness with no data
    dependencies installed can still generate a sweep."""
    if topic not in _REGISTRY:
        try:
            __import__(f'{__name__}.{topic}', fromlist=[topic])
        except ImportError:
            # no module for this topic: it has no oracle yet, which the
            # KeyError below reports as the absence it is
            pass
    if topic not in _REGISTRY:
        raise KeyError(f'no oracle for topic {topic!r}; '
                       f'have {sorted(_REGISTRY)}')
    return _REGISTRY[topic]()


def available() -> List[str]:
    for topic in ('outbreak', 'cameo', 'macrofin'):
        try:
            get(topic)
        except Exception:
            pass
    return sorted(_REGISTRY)
