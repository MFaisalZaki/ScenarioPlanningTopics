"""Tempo — the calendar layer over step-indexed futures.

The planning encoding is deliberately timeless: a step is "the next
newsworthy beat", not a unit of time (shape.lp forces one plot-advancing
event per step and says nothing about how much calendar passes between
them). This module adds metric time OUTSIDE the solver: a curated latency
prior per event type — how many days typically separate this beat from
the previous one — and cumulative timelines with uncertainty bands.

The table is a modelling knob, not a measurement, exactly like the
grounder's trait tables: edit in place, or calibrate empirically. Two
calibration hooks exist in the backtest harness:

  - the --delta sweep finds which realized duration the portfolio's
    dynamics best describe (average tempo of a whole horizon);
  - every fired leading indicator yields a (predicted day, realized day)
    pair — backtest.py scores them (the timing section of each window
    report), and enough windows turn this prior into a fit. Caveat noted
    there: common event classes (standing-war sanctions) fire on day one
    of any window, so only rare indicator classes carry timing signal.

Honesty rule: tempo output is always a WINDOW (lo–hi band from summed
per-step ranges), never a date. The bands are wide by design — the
model's authority is structure and order; calendar claims carry their
uncertainty visibly. Timing never enters the behaviour signature or the
plausibility objective: two tellings of the same story on different
calendars are the same future.

Level 2 lives in src/encodings/tempo.lp: the same priors, exported as
ASP facts (tempo_facts() below), make each step's duration a solver
choice — enabling hard calendar constraints (deadlines, span caps) that
prune classes no calendar can save. The split of labor: the SOLVER
decides feasibility (which classes survive a deadline); fit() below
computes the most plausible calendar of a surviving plan — closest to
the typicals under the same caps — exactly and in Python, because every
calendar constraint is an upper bound on a prefix sum, which makes the
lo-calendar the feasibility witness and the smoothing a separable
greedy. The driver stamps it on each returned plan (plan.tempo_spans),
and timeline() follows it: 'day' tracks the fitted calendar, lo/hi keep
the prior bands.
"""

# days from the PREVIOUS beat: (lo, typical, hi). Curated priors:
# diplomatic signalling moves in days, coercion packages in a week or
# three, force posture and economic realignment in weeks to a month.
TYPICAL_DAYS = {
    'demand':             (1, 2, 5),
    'divert':             (1, 3, 7),
    'condemn':            (1, 2, 4),
    'threaten':           (1, 3, 7),
    'impose-sanctions':   (3, 7, 21),
    'sanction-dependent': (3, 7, 21),
    'sanction-supplier':  (3, 7, 21),
    'mobilize':           (7, 14, 30),
    'back-ally':          (1, 3, 7),
    'join-war':           (2, 7, 14),
    'attack':             (2, 5, 14),
    'strike':             (1, 4, 10),
    'offensive':          (7, 14, 30),
    'consult':            (2, 4, 10),
    'mediate':            (3, 7, 14),
    'mediate-conflict':   (5, 10, 21),
    'ceasefire':          (3, 7, 21),
    'deescalate':         (5, 10, 30),
    'negotiate':          (7, 14, 30),
    'provide-aid':        (3, 7, 14),
    'forge-ties':         (7, 14, 30),
    'protest':            (1, 3, 7),
    'crackdown':          (1, 3, 7),
    'concede':            (2, 7, 21),
    # v8 de-escalation package: stand-downs and relief take weeks,
    # rebuilding is the slowest beat on the board
    'demobilize':         (7, 14, 30),
    'recover':            (14, 30, 60),
    'lift-sanctions':     (3, 7, 21),
}

# unlisted actions (future domain versions): a middling week-scale beat
DEFAULT_DAYS = (2, 5, 14)

# deadline families: one name covering several event types. Anything not
# listed here is a one-member family of itself.
FAMILIES = {'war': ('attack', 'strike', 'join-war')}


def family_bases(name):
    """The lifted event names a deadline family covers."""
    return FAMILIES.get(name, (name,))


def step_days(action_name):
    """(lo, typical, hi) days for one event, tolerant of the compiled
    underscore spelling ('provide_aid') and or-branch suffixes."""
    name = str(action_name).replace('_', '-')
    while name and name[-1].isdigit() and '-' in name:
        name = name.rsplit('-', 1)[0]      # strip a compiled _<i> suffix
    return TYPICAL_DAYS.get(name, DEFAULT_DAYS)


def timeline(action_names, spans=None):
    """Cumulative day estimates, one record per step:
    [{'action', 'lo', 'day', 'hi'}, ...] — 'day' is the running typical
    total, lo/hi the running band. With `spans` (the solver-chosen
    per-step days from temporal mode, one int per action), 'day' follows
    the chosen calendar instead of the typicals; the bands stay the
    priors'."""
    if spans is not None and len(spans) != len(action_names):
        spans = None   # defensive: stale or foreign plan, fall back
    out, lo, typ, hi = [], 0, 0, 0
    for i, name in enumerate(action_names):
        dlo, dtyp, dhi = step_days(name)
        lo, hi = lo + dlo, hi + dhi
        typ += spans[i] if spans is not None else dtyp
        out.append({'action': str(name), 'lo': lo, 'day': typ, 'hi': hi})
    return out


def fit(action_names, caps):
    """The typical-closest calendar satisfying prefix caps: per-step
    days, starting at each step's typical prior and shrinking (never
    below lo) until every cap holds. caps is [(k, max_days)] — the
    first k steps must fit inside max_days (1-based inclusive; the
    driver derives k from deadline families and span_max). Processing
    caps in ascending k and shrinking the latest slack first is exactly
    optimal for total |D - typical|: every cut also relaxes all later
    caps. Assumes the caps are satisfiable at the lo bounds — true for
    any plan the temporal solver returned, since the solver enforced
    the same caps; raises ValueError otherwise (a foreign plan)."""
    los = [step_days(n)[0] for n in action_names]
    days = [step_days(n)[1] for n in action_names]
    for k, max_days in sorted(caps):
        excess = sum(days[:k]) - max_days
        for i in reversed(range(k)):
            if excess <= 0:
                break
            cut = min(excess, days[i] - los[i])
            days[i] -= cut
            excess -= cut
        if excess > 0:
            raise ValueError(f'prefix cap ({k}, {max_days}) infeasible '
                             'even at the lo bounds')
    return days


def tempo_facts():
    """The priors as ASP facts for the Level-2 encoding
    (src/encodings/tempo.lp), in the compiled task's underscore
    spelling — one source of truth for both levels."""
    lines = [f'tempoPrior("{name.replace("-", "_")}", {lo}, {typ}, {hi}).'
             for name, (lo, typ, hi) in sorted(TYPICAL_DAYS.items())]
    lines.append('tempoDefault({}, {}, {}).'.format(*DEFAULT_DAYS))
    return '\n'.join(lines)


def span(tl):
    """(lo, typical, hi) total days of a timeline (None when empty)."""
    if not tl:
        return None
    last = tl[-1]
    return (last['lo'], last['day'], last['hi'])


def _weeks(d):
    return max(1, round(d / 7))


def fmt_when(lo, typ, hi):
    """A window phrase: days when short, weeks when long — '≈ day 9
    (range 5–18)' / '≈ week 6 (weeks 3–12)'."""
    if typ < 21:
        return f'≈ day {typ} (range {lo}–{hi})'
    return f'≈ week {_weeks(typ)} (weeks {_weeks(lo)}–{_weeks(hi)})'
