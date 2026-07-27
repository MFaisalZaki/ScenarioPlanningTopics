"""What actually happened, for the outbreak topic.

`OutbreakGrounder` reads OxCGRT, a JHU-style case series and WHO's
Disease Outbreak News BACKWARD from an as-of date to build a board. This
walks the same three sources FORWARD from the same date and reads out
what the record then did — as typed beats over the topic's own domain,
as the ladders at the close, and as the feature vector the run was
spreading on.

It subclasses the grounder rather than re-parsing anything, so the
thresholds that classify the realized ladder are BY CONSTRUCTION the
thresholds that classified the opening board. If they are wrong they are
wrong on both sides, which is the only way a comparison between them
means anything.

WHAT THE RECORD CANNOT SAY, and is therefore not allowed to score:

    support_source     no fetched source records bilateral aid or WHO
                       deployments; OxCGRT tracks policy, not assistance
    containment_mode   five of its seven readings are derivable, but
                       `elimination` and `who_mission` are not, so a
                       telling that called a WHO mission would be
                       scored wrong for being right
    protagonist,       an election over the board, not an event: the
    antagonist,        record has no opinion on whose story it was
    cast_size, ...

Those axes are returned in `unscoreable_axes` and dropped from the
feature score. A gap in the data must never read as a miss by the
generator.

THREE PLACES THE DERIVATION IS LOSSY, all recorded as gaps:

  * C8 is ONE NATIONAL LEVEL and the domain models a bilateral posture,
    so one realized travel-control move fans out to every corridor the
    country has — the same overstatement `ground()` already makes for
    the opening board, kept identical here on purpose.
  * A rung move of more than one step has no jump action, so it chains
    (`clear` -> `clusters` is `seed` then `establish`) and lands two
    beats inside one week.
  * The epidemic ladder counts over a 14-day window, so consecutive
    weekly beats overlap by seven days and a transition at beat k is
    half-driven by data already inside beat k-1.
"""

from __future__ import annotations

import os
import sys
from datetime import date, timedelta
from math import ceil
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import Beat, Oracle, Realized, register

# the topic package lives in examples/, beside this harness
_EXAMPLES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))), 'examples')
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)


#: the epidemic ladder, low to high
TRANSMISSION = ('clear', 'imported', 'clusters', 'community')
#: the health-system ladder, best to worst
CAPACITY = ('capacity-ample', 'capacity-strained', 'capacity-overwhelmed')
#: the border ladder, open to shut
BORDER = ('border-open', 'screening', 'restricted', 'sealed')

#: every action of the domain, by the coarse family `beat-family` scores
#: on. Names not listed fall to 'other'.
FAMILY = {}
for _name in ('close-schools', 'close-workplaces', 'ban-gatherings',
              'order-stay-at-home', 'mandate-masks', 'declare-emergency',
              'screen-arrivals', 'quarantine-arrivals', 'seal-border',
              'withhold-supplies'):
    FAMILY[_name] = 'tighten'
for _name in ('reopen-schools', 'reopen-workplaces', 'allow-gatherings',
              'lift-stay-at-home', 'lift-masks', 'end-emergency',
              'ease-arrivals', 'reopen-border', 'resume-travel',
              'lift-embargo'):
    FAMILY[_name] = 'ease'
for _name in ('emerge', 'seed', 'establish', 'resurge', 'surge',
              'escape-immunity', 'overwhelm-care', 'overwhelm-care-strained'):
    FAMILY[_name] = 'spread'
for _name in ('wane', 'recede', 'screen-and-isolate', 'suppress-transmission',
              'contain-outbreak', 'certify-elimination'):
    FAMILY[_name] = 'recede'
for _name in ('donate-countermeasures', 'deploy-team', 'deploy-mission',
              'allocate-countermeasures', 'surge-hospitals',
              'rebuild-capacity', 'vaccinate', 'request-assistance'):
    FAMILY[_name] = 'aid'
for _name in ('notify-who', 'declare-pheic', 'issue-recommendations',
              'declare-over', 'close-mission', 'scale-testing',
              'trace-contacts', 'stand-down-surveillance'):
    FAMILY[_name] = 'signal'

#: the axes the record has no way to settle. Listed with the reason,
#: because "unscoreable" is a claim that has to be defensible.
UNSCOREABLE = {
    'support_source': 'no fetched source records bilateral aid or WHO '
                      'deployments',
    'containment_mode': 'elimination and who_mission are invisible to '
                        'OxCGRT and the case series, so two of seven '
                        'readings cannot be distinguished from the rest',
    'protagonist': 'an election over the board, not an event',
    'antagonist': 'an election over the board, not an event',
    'cast_size': 'the record has no cast: every panel country is in it',
    'story_length': 'the record fills every beat it has data for',
    'class_variety': 'a property of the telling, not of the record',
    'dyads_touched': 'a property of the telling, not of the record',
    'relation_kinds': 'a property of the telling, not of the record',
}

#: the five fluents outbreak.lp counts toward `terminal_stringency`
MEASURE_FLUENTS = ('schools-closed', 'workplaces-closed', 'gatherings-banned',
                   'stay-at-home', 'masks-required')

# ----------------------------------------------------------------------
# WHAT THE THREE SOURCES CAN SEE.
#
# The scored denominator, and the most consequential table in this file.
# A domain action outside it is not scored — neither as a hit nor as a
# miss — because no fetched series is in a position to confirm or refute
# it. The three sources between them observe:
#
#   OxCGRT          the policy instruments, as indicator levels
#   the case series the epidemic and health-system ladders
#   OxCGRT C8       the border ladder
#
# and nothing else. In particular NOTHING here records assistance:
# `deploy-mission`, `deploy-team`, `donate-countermeasures`,
# `allocate-countermeasures` and `request-assistance` are exactly the
# beats a good outbreak story is made of, and they are invisible.
#
# That asymmetry is why this table has to exist. The climatology null
# draws its beats from OxCGRT's own transition counts, so it is 100%
# observable by construction; the engine spends its best beats on the
# aid and coordination arc. Scoring the invisible ones as misses would
# report that chance beats the engine — an artefact of the instrument,
# not a finding about the system.
# ----------------------------------------------------------------------
OBSERVABLE = frozenset({
    # --- OxCGRT policy instruments, on floor crossings ---
    'close-schools', 'reopen-schools', 'close-workplaces',
    'reopen-workplaces', 'ban-gatherings', 'allow-gatherings',
    'order-stay-at-home', 'lift-stay-at-home', 'mandate-masks', 'lift-masks',
    'scale-testing', 'stand-down-surveillance', 'trace-contacts', 'vaccinate',
    # --- OxCGRT C8, the border ladder ---
    'screen-arrivals', 'quarantine-arrivals', 'seal-border',
    'ease-arrivals', 'reopen-border', 'resume-travel',
    # --- the case series, the epidemic ladder ---
    'emerge', 'seed', 'establish', 'resurge', 'surge', 'escape-immunity',
    'wane', 'recede', 'screen-and-isolate', 'suppress-transmission',
    'contain-outbreak',
    # --- the case series, the health-system ladder ---
    'overwhelm-care', 'overwhelm-care-strained', 'surge-hospitals',
    'rebuild-capacity',
})

#: ...and why each of the rest is invisible, so the exclusion is
#: auditable rather than asserted
UNOBSERVABLE_WHY = {
    'request-assistance': 'no fetched source records IHR requests',
    'deploy-mission': 'no fetched source records WHO deployments',
    'deploy-team': 'no fetched source records bilateral missions',
    'donate-countermeasures': 'no fetched source records consignments',
    'allocate-countermeasures': 'no fetched source records allocations',
    'withhold-supplies': 'no fetched source records export controls',
    'lift-embargo': 'no fetched source records export controls',
    'notify-who': 'no fetched source records IHR notifications',
    'declare-pheic': 'a single global event, not a panel-country series',
    'issue-recommendations': 'no fetched source records IHR recommendations',
    'declare-over': 'no fetched source records outbreak closure',
    'close-mission': 'no fetched source records WHO deployments',
    'certify-elimination': 'no fetched source certifies elimination',
    'declare-emergency': 'not an OxCGRT indicator; the board infers it '
                         'editorially from a confinement order',
    'end-emergency': 'not an OxCGRT indicator',
}


@register
class OutbreakOracle(Oracle):

    topic = 'outbreak'

    def __init__(self, quiet: bool = True):
        self.quiet = quiet
        self._cache: Dict[Tuple, Realized] = {}
        self._boards: Dict[Tuple, Dict[str, Any]] = {}

    # --- the reader -------------------------------------------------------

    def _opening_board(self, as_of: str, panel: Sequence[str]):
        """The board as it stood at T, memoized.

        `board()` re-reads a 44 MB policy panel every call, and
        `terminal_of` is called once PER TELLING — so without this a
        k=8 cell paid for eight full re-parses of the same file to
        answer the same question.
        """
        key = (as_of, tuple(panel))
        if key not in self._boards:
            from outbreak.grounder import OutbreakGrounder
            reader = OutbreakGrounder(list(panel), as_of=as_of,
                                      quiet=self.quiet)
            self._boards[key] = (reader, reader.board())
        return self._boards[key]

    def _grounders(self, as_of: str, horizon: int, panel: Sequence[str]):
        """Two readers over one cache: the board's own (vintage-correct
        denominators, the same population the opening ladder used) and
        one dated at the far edge of the window, whose series therefore
        run all the way through it."""
        from outbreak.grounder import OutbreakGrounder

        end = (date.fromisoformat(as_of)
               + timedelta(days=7 * horizon)).isoformat()
        at_t = OutbreakGrounder(list(panel), as_of=as_of, quiet=self.quiet)
        through = OutbreakGrounder(list(panel), as_of=end, quiet=self.quiet)
        return at_t, through, end

    # --- the policy panel, walked forward ---------------------------------

    def _policy_forward(self, reader, start: date, end: date):
        """({iso2: {indicator: level}} per beat, [(when, iso2, col, was, now)]).

        The scan keeps reading rows at or before `start` so the baseline
        is warm — otherwise the first move after T looks like a first
        observation and is dropped, which is the one mistake that would
        silently empty the realized stream.
        """
        header, rows = reader._csv(reader.OXCGRT, 'oxcgrt-national.csv')
        if header is None:
            return {}, [], ['no OxCGRT panel: no realized policy beat']
        ix = {c: i for i, c in enumerate(header)}
        for col in ('CountryCode', 'Date', 'Jurisdiction'):
            if col not in ix:
                return {}, [], [f'OxCGRT: no {col} column']
        want = {reader.COUNTRIES[c][1]: c for c in reader.panel}
        lo = int(start.strftime('%Y%m%d'))
        hi = int(end.strftime('%Y%m%d'))

        columns = ({c for c, _ in reader.MEASURE_LEVELS.values()}
                   | {c for c, _ in reader.GATHERING_LEVELS}
                   | {'C8EV_International travel controls'})

        def level(row, col):
            i = ix.get(col)
            if i is None or i >= len(row) or not row[i].strip():
                return None
            try:
                return float(row[i])
            except ValueError:
                return None

        previous: Dict[Tuple[str, str], float] = {}
        moves: List[Tuple[int, str, str, float, float]] = []
        # the standing level per country at the close of each beat
        per_beat: Dict[int, Dict[str, Dict[str, float]]] = {}
        latest: Dict[Tuple[int, str], int] = {}

        for row in rows:
            if row[ix['Jurisdiction']] != 'NAT_TOTAL':
                continue
            code = want.get(row[ix['CountryCode']])
            if code is None:
                continue
            try:
                when = int(row[ix['Date']])
            except ValueError:
                continue
            if when > hi:
                continue
            for col in columns:
                value = level(row, col)
                if value is None:
                    continue
                was = previous.get((code, col))
                previous[(code, col)] = value
                if was is not None and value != was and when > lo:
                    moves.append((when, code, col, was, value))
            beat = self._beat_of(when, start)
            if beat is None:
                continue
            slot = per_beat.setdefault(beat, {})
            if latest.get((beat, code), -1) <= when:
                latest[(beat, code)] = when
                slot[code] = {c: level(row, c) for c in columns}

        gaps = []
        missing = sorted(set(reader.panel) - {c for _, c, _, _, _ in moves})
        if missing:
            gaps.append(f'no OxCGRT transition in the window for {missing}')
        moves.sort()
        return per_beat, moves, gaps

    @staticmethod
    def _beat_of(stamp: int, start: date) -> Optional[int]:
        """A YYYYMMDD stamp -> the beat index it falls in, 1-based."""
        try:
            when = date(stamp // 10000, (stamp // 100) % 100, stamp % 100)
        except ValueError:
            return None
        days = (when - start).days
        if days <= 0:
            return 0
        return int(ceil(days / 7.0))

    # --- the case series, walked forward ----------------------------------

    def _rungs_forward(self, reader, series, denominators, start: date,
                       horizon: int):
        """{beat: {iso2: (transmission, capacity, contained)}} for beats
        0..horizon, classified with the grounder's OWN thresholds on a
        prefix of the series ending at that beat."""
        out: Dict[int, Dict[str, Tuple[str, str, bool]]] = {}
        for beat in range(0, horizon + 1):
            edge = start + timedelta(days=7 * beat)
            slot = out.setdefault(beat, {})
            for code in reader.panel:
                whole = series.get(code) or []
                prefix = [(d, n) for d, n in whole if d <= edge]
                pop = (denominators.get(code) or {}).get('population')
                new = reader._new_over(prefix, reader.WINDOW)
                prior = reader._new_over(prefix, reader.CONTAINED_LOOKBACK,
                                         end=reader.WINDOW)
                incidence = 1e6 * new / pop if pop else (new and 1e9)

                contained = False
                if new == 0:
                    rung = 'clear'
                    contained = prior > 0
                elif incidence < reader.IMPORTED_MAX:
                    rung = 'imported'
                elif incidence < reader.CLUSTER_MAX:
                    rung = 'clusters'
                else:
                    rung = 'community'

                beds = max((denominators.get(code) or {}).get('beds') or 0.0,
                           reader.BEDS_FLOOR)
                pressure = incidence / beds
                capacity = ('capacity-overwhelmed'
                            if pressure >= reader.OVERWHELM_PRESSURE
                            else 'capacity-strained'
                            if pressure >= reader.STRAIN_PRESSURE
                            else 'capacity-ample')
                slot[code] = (rung, capacity, contained)
        return out

    # --- turning ladder moves into typed beats ----------------------------

    def _pathogen_beats(self, reader, rungs, standing, links, reservoir,
                        pathogen, beat, gaps):
        """The realized epidemic moves of one beat, as domain actions.

        A move of more than one rung chains, because the domain has no
        jump action; which action a single rung move IS depends on what
        was standing when it happened, which is exactly the judgement the
        domain's preconditions encode.
        """
        beats: List[Beat] = []
        before, after = rungs.get(beat - 1, {}), rungs.get(beat, {})
        for code in sorted(after):
            was, now, _ = before.get(code, ('clear', 'capacity-ample', False))
            rung, capacity, contained = after[code]
            lo, hi = TRANSMISSION.index(was), TRANSMISSION.index(rung)
            name = reader.pddl_name(code)
            levels = (standing.get(beat - 1) or {}).get(code) or {}

            if hi > lo:
                for step in range(lo, hi):
                    if step == 0:
                        _, _, was_contained = before.get(
                            code, (None, None, False))
                        if was_contained:
                            action, args = 'resurge', (pathogen, name)
                        else:
                            source = self._source_of(code, before, links)
                            if source:
                                action = 'seed'
                                args = (pathogen, name,
                                        reader.pddl_name(source))
                            elif code in reservoir:
                                action, args = 'emerge', (pathogen, name)
                            else:
                                gaps.append(
                                    f'beat {beat}: {name} rose off zero with '
                                    f'no contained mark, no infected corridor '
                                    f'and no reservoir — the domain has no '
                                    f'action for it')
                                continue
                    elif step == 1:
                        action, args = 'establish', (pathogen, name)
                    else:
                        vaccinated = (levels.get('H7_Vaccination policy')
                                      or 0) >= 1
                        action = 'escape-immunity' if vaccinated else 'surge'
                        args = (pathogen, name)
                    beats.append(Beat(beat, action, args, 'spread',
                                      'jhu-case-series',
                                      1.0 if hi - lo == 1 else 0.6))
            elif hi < lo:
                for step in range(lo, hi, -1):
                    if step == 3:
                        heavy = ((levels.get('C6M_Stay at home requirements')
                                  or 0) >= 2
                                 or (levels.get('C4M_Restrictions on gatherings')
                                     or 0) >= 3)
                        action = ('suppress-transmission' if heavy else 'wane')
                        args = ((name, pathogen) if heavy
                                else (pathogen, name))
                    elif step == 2:
                        testing = (levels.get('H2_Testing policy') or 0) >= 2
                        tracing = (levels.get('H3_Contact tracing') or 0) >= 1
                        if hi == 0 and testing and tracing:
                            beats.append(Beat(beat, 'contain-outbreak',
                                              (name, pathogen), 'recede',
                                              'jhu-case-series', 0.6))
                            break
                        action, args = 'recede', (pathogen, name)
                    else:
                        testing = (levels.get('H2_Testing policy') or 0) >= 2
                        if not testing:
                            gaps.append(
                                f'beat {beat}: {name} fell to zero with no '
                                f'testing policy standing — screen-and-isolate '
                                f'needs one, so the move is not expressible')
                            continue
                        action, args = 'screen-and-isolate', (name, pathogen)
                    beats.append(Beat(beat, action, args,
                                      FAMILY.get(action, 'recede'),
                                      'jhu-case-series',
                                      1.0 if lo - hi == 1 else 0.6))

            # --- the health-system ladder ---------------------------------
            was_capacity = before.get(code, (None, 'capacity-ample', None))[1]
            lo_c, hi_c = CAPACITY.index(was_capacity), CAPACITY.index(capacity)
            for step in range(min(lo_c, hi_c), max(lo_c, hi_c)):
                if hi_c > lo_c:
                    if rung != 'community':
                        gaps.append(
                            f'beat {beat}: {name} lost capacity without '
                            f'community transmission — overwhelm-care needs '
                            f'it, so the move is not expressible')
                        continue
                    action = ('overwhelm-care' if step == 0
                              else 'overwhelm-care-strained')
                    beats.append(Beat(beat, action, (pathogen, name), 'spread',
                                      'jhu-case-series', 0.7))
                else:
                    if step == 1:
                        beats.append(Beat(beat, 'surge-hospitals', (name,),
                                          'aid', 'jhu-case-series', 0.7))
                    elif contained:
                        beats.append(Beat(beat, 'rebuild-capacity', (name,),
                                          'aid', 'jhu-case-series', 0.7))
                    else:
                        gaps.append(
                            f'beat {beat}: {name} recovered capacity without '
                            f'a contained mark — rebuild-capacity needs one')
        return beats

    @staticmethod
    def _source_of(code, before, links):
        """A corridor neighbour that already had it — what `seed` needs
        to name as its source."""
        for a, b in sorted(links):
            if b != code:
                continue
            rung = (before.get(a) or ('clear',))[0]
            if rung in ('clusters', 'community'):
                return a
        return None

    # --- the whole record -------------------------------------------------

    def realized(self, as_of: str, horizon: int,
                 panel: Sequence[str]) -> Realized:
        key = (as_of, horizon, tuple(panel))
        if key in self._cache:
            return self._cache[key]

        at_t, through, end = self._grounders(as_of, horizon, panel)
        start = date.fromisoformat(as_of)
        record = Realized(topic=self.topic, as_of=as_of, horizon=horizon)

        series = through.cases()
        denominators = at_t.denominators()
        standing, moves, policy_gaps = self._policy_forward(
            through, start, date.fromisoformat(end))
        record.gaps += policy_gaps

        links, _partners, _supply = at_t.corridors()
        _reader, board = self._opening_board(as_of, panel)
        pathogen = board['pathogen']
        reservoir = set(board['reservoir'])

        rungs = self._rungs_forward(through, series, denominators,
                                    start, horizon)

        beats: List[Beat] = []
        for beat in range(1, horizon + 1):
            beats += self._pathogen_beats(through, rungs, standing, links,
                                          reservoir, pathogen, beat,
                                          record.gaps)

        # --- the policy stream, on floor crossings ------------------------
        crossings = {
            'C1M_School closing': (2, 'close-schools', 'reopen-schools'),
            'C2M_Workplace closing': (2, 'close-workplaces',
                                      'reopen-workplaces'),
            'C6M_Stay at home requirements': (2, 'order-stay-at-home',
                                              'lift-stay-at-home'),
            'H6M_Facial Coverings': (2, 'mandate-masks', 'lift-masks'),
            'H2_Testing policy': (2, 'scale-testing',
                                  'stand-down-surveillance'),
            'H3_Contact tracing': (1, 'trace-contacts', None),
            'H7_Vaccination policy': (1, 'vaccinate', None),
            'C4M_Restrictions on gatherings': (3, 'ban-gatherings',
                                               'allow-gatherings'),
            'C3M_Cancel public events': (2, 'ban-gatherings',
                                         'allow-gatherings'),
        }
        for when, code, col, was, now in moves:
            beat = self._beat_of(when, start)
            if beat is None or not 1 <= beat <= horizon:
                continue
            name = through.pddl_name(code)
            if col in crossings:
                floor, up, down = crossings[col]
                if was < floor <= now and up:
                    beats.append(Beat(beat, up, (name,), FAMILY.get(up, 'other'),
                                      'oxcgrt', 1.0))
                elif now < floor <= was and down:
                    beats.append(Beat(beat, down, (name,),
                                      FAMILY.get(down, 'other'), 'oxcgrt', 1.0))
            elif col == 'C8EV_International travel controls':
                # ONE national level standing in for a bilateral posture:
                # the move fans out to every corridor the country has,
                # the same overstatement the opening board makes
                was_rung = BORDER.index(through.BORDER_RUNGS.get(int(was),
                                                                 'border-open'))
                now_rung = BORDER.index(through.BORDER_RUNGS.get(int(now),
                                                                 'border-open'))
                if was_rung == now_rung:
                    continue
                partners = sorted({b for a, b in links if a == code})
                if not partners:
                    continue
                ladder = ('screen-arrivals', 'quarantine-arrivals',
                          'seal-border')
                easing = ('resume-travel', 'reopen-border', 'ease-arrivals')
                steps = (range(was_rung, now_rung) if now_rung > was_rung
                         else range(was_rung - 1, now_rung - 1, -1))
                for step in steps:
                    action = (ladder[step] if now_rung > was_rung
                              else easing[step])
                    for other in partners:
                        beats.append(Beat(
                            beat, action,
                            (name, through.pddl_name(other)),
                            FAMILY.get(action, 'other'), 'oxcgrt-c8',
                            0.5))
                record.gaps.append(
                    f'beat {beat}: {name} moved C8 {int(was)}->{int(now)}, '
                    f'applied to all {len(partners)} corridors (OxCGRT has '
                    f'one national level, the domain a bilateral posture)')

        # Two indicators can cross their floors in one week and mean the
        # same beat — C3M and C4M both raise `gatherings-banned`, and the
        # domain admits it once (its precondition is `not
        # gatherings-banned`). Identical beats are therefore ONE beat;
        # keeping both would inflate the record a telling is scored
        # against, which is a bias in the generator's favour.
        seen = set()
        deduped = []
        for beat in sorted(beats, key=lambda b: (b.index, b.action, b.args)):
            key = (beat.index, beat.action, beat.args)
            if key in seen:
                continue
            seen.add(key)
            deduped.append(beat)
        record.beats = deduped
        beats = deduped

        # --- the closing board --------------------------------------------
        closing = rungs.get(horizon, {})
        last_levels = (standing.get(horizon)
                       or standing.get(max(standing) if standing else 0) or {})
        record.terminal = {
            'transmission': {through.pddl_name(c): v[0]
                             for c, v in closing.items()},
            'capacity': {through.pddl_name(c): v[1]
                         for c, v in closing.items()},
            'border': {through.pddl_name(c): through.BORDER_RUNGS.get(
                int((last_levels.get(c) or {}).get(
                    'C8EV_International travel controls') or 0), 'border-open')
                for c in through.panel},
        }

        # --- the record's own feature vector ------------------------------
        record.features = self._features(through, rungs, standing, beats,
                                         horizon)
        record.unscoreable_axes = sorted(UNSCOREABLE)
        record.gaps += [f'{axis}: {why}' for axis, why in
                        sorted(UNSCOREABLE.items())
                        if axis in ('support_source', 'containment_mode')]

        if not series:
            record.gaps.append('no case series reached this window: the '
                               'epidemic ladder cannot be read, so no '
                               'pathogen beat is derivable')
        self._cache[key] = record
        return record

    def _features(self, reader, rungs, standing, beats, horizon):
        """The axes the record CAN settle, in the encoding's own terms."""
        tighten = {b.index for b in beats if b.family == 'tighten'}
        ease = {b.index for b in beats if b.family == 'ease'}

        up = down = 0
        for beat in range(1, horizon + 1):
            before, after = rungs.get(beat - 1, {}), rungs.get(beat, {})
            for code, (rung, _c, _k) in after.items():
                was = (before.get(code) or ('clear',))[0]
                delta = TRANSMISSION.index(rung) - TRANSMISSION.index(was)
                up += max(0, delta)
                down += max(0, -delta)

        # `spread_reach` counts countries the pathogen ARRIVED in — the
        # feature reads `seed` only, so the record counts the same thing
        reach = {b.args[1] for b in beats if b.action == 'seed' and len(b.args) > 1}

        features: Dict[str, Any] = {
            'closure_beats': len(tighten),
            'easing_beats': len(ease),
            'net_transmission_drift': up - down,
            'spread_reach': len(reach),
        }

        # the stringency band, over the five fluents outbreak.lp counts
        last = standing.get(horizon) or {}
        floors = {'schools-closed': ('C1M_School closing', 2),
                  'workplaces-closed': ('C2M_Workplace closing', 2),
                  'stay-at-home': ('C6M_Stay at home requirements', 2),
                  'masks-required': ('H6M_Facial Coverings', 2)}
        bands = {}
        for code, levels in last.items():
            standing_count = sum(
                1 for _mark, (col, floor) in floors.items()
                if (levels.get(col) or 0) >= floor)
            if ((levels.get('C3M_Cancel public events') or 0) >= 2
                    or (levels.get('C4M_Restrictions on gatherings') or 0) >= 3):
                standing_count += 1
            bands[reader.pddl_name(code)] = (
                'none' if standing_count == 0 else
                'light' if standing_count <= 2 else
                'moderate' if standing_count <= 4 else 'severe')
        features['_stringency_by_country'] = bands
        features['_transmission_by_country'] = {
            reader.pddl_name(c): v[0]
            for c, v in (rungs.get(horizon) or {}).items()}
        features['_opening_transmission_by_country'] = {
            reader.pddl_name(c): v[0]
            for c, v in (rungs.get(0) or {}).items()}
        return features

    # --- protagonist-relative axes ----------------------------------------

    def feature_record(self, ledger: Dict[str, Any],
                       record: Realized) -> Dict[str, Any]:
        """The record's feature vector AS IT APPLIES to one telling.

        Three axes are protagonist-relative — the record has a rung for
        every country and the telling names one. Resolving them here,
        against the telling's own elected focal, is what makes the
        comparison fair: the record is not asked to have guessed who the
        story was about.
        """
        out = {k: v for k, v in record.features.items()
               if not k.startswith('_')}
        focal = ledger.get('focal')
        if focal:
            terminal = record.features.get('_transmission_by_country') or {}
            opening = record.features.get(
                '_opening_transmission_by_country') or {}
            bands = record.features.get('_stringency_by_country') or {}
            if focal in terminal:
                out['terminal_transmission'] = terminal[focal]
            if focal in opening:
                out['opening_transmission'] = opening[focal]
            if focal in bands:
                out['terminal_stringency'] = bands[focal]
        return out

    # --- replaying a telling's own closing board --------------------------

    def terminal_of(self, ledger: Dict[str, Any], as_of: str, horizon: int,
                    panel: Sequence[str]) -> Dict[str, Dict[str, str]]:
        """The closing ladders a GENERATED telling implies.

        A ledger records beats, not states, so the closing board is the
        opening one with every beat's ladder move applied — using the
        same rung tables the record is read with, so the two sides of the
        comparison cannot drift apart.
        """
        at_t, board = self._opening_board(as_of, panel)
        transmission = {at_t.pddl_name(c): v
                        for c, v in board['transmission'].items()}
        capacity = {at_t.pddl_name(c): v for c, v in board['capacity'].items()}
        border = {at_t.pddl_name(c): board['border'][c] for c in at_t.panel}

        up = {'emerge': 1, 'seed': 1, 'resurge': 1, 'establish': 1,
              'surge': 1, 'escape-immunity': 1}
        down = {'wane': 1, 'recede': 1, 'screen-and-isolate': 1,
                'suppress-transmission': 1, 'contain-outbreak': 2}
        border_up = {'screen-arrivals': 1, 'quarantine-arrivals': 1,
                     'seal-border': 1}
        border_down = {'resume-travel': 1, 'reopen-border': 1,
                       'ease-arrivals': 1}

        def move(table, subject, steps, ladder):
            if subject not in table:
                return
            index = ladder.index(table[subject]) + steps
            table[subject] = ladder[max(0, min(len(ladder) - 1, index))]

        for beat in ledger.get('beats') or []:
            action = beat['action']
            args = [str(a) for a in (beat.get('args') or ())]
            if not args:
                continue
            if action in up:
                subject = args[1] if len(args) > 1 else args[0]
                move(transmission, subject, up[action], TRANSMISSION)
            elif action in down:
                # the pathogen's own moves name (pathogen, country); the
                # state's name (country, pathogen) — the country is
                # whichever argument the board knows
                subject = next((a for a in args if a in transmission), None)
                if subject:
                    move(transmission, subject, -down[action], TRANSMISSION)
            elif action in ('overwhelm-care', 'overwhelm-care-strained'):
                subject = next((a for a in args if a in capacity), None)
                if subject:
                    move(capacity, subject, 1, CAPACITY)
            elif action == 'surge-hospitals':
                move(capacity, args[0], -1, CAPACITY)
            elif action == 'rebuild-capacity':
                move(capacity, args[0], -1, CAPACITY)
            elif action in border_up:
                move(border, args[0], border_up[action], BORDER)
            elif action in border_down:
                move(border, args[0], -border_down[action], BORDER)

        return {'transmission': transmission, 'capacity': capacity,
                'border': border}

    def family_of(self, action: str, args: Tuple[str, ...]) -> str:
        return FAMILY.get(action, 'other')

    def observable(self, action: str, args: Tuple[str, ...]) -> bool:
        return action in OBSERVABLE

    # --- the climatology null ---------------------------------------------

    def base_rates(self, as_of: str, panel: Sequence[str]):
        """{(action, args): frequency} from OxCGRT transitions BEFORE T.

        `policy()` already counts exactly this — every indicator move at
        or before the as-of date, by class — so the null is drawn from
        the grounder's own reading of the record and cannot peek past the
        board's own horizon.

        The counts are class-level and the domain's actions take a
        country, so each class is spread over the panel in proportion to
        how much of the epidemic each country was carrying at T. That is
        the strongest honest form of the baseline: it knows the usual
        moves AND the usual mover, and still knows nothing about order.
        """
        from outbreak.grounder import OutbreakGrounder

        reader = OutbreakGrounder(list(panel), as_of=as_of, quiet=self.quiet)
        _standing, counts = reader.policy()
        if not counts:
            return {}
        board = reader.board()
        burden = board.get('burden') or {}
        total = sum(burden.values()) or 1

        weights = {}
        for action, n in counts.items():
            for code in reader.panel:
                share = burden.get(code, 0) / total
                if share <= 0:
                    continue
                weights[(action, (reader.pddl_name(code),))] = n * share
        return weights
