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
calendars are the same future (that is Level 2 in the design discussion,
deliberately not built here).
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
}

# unlisted actions (future domain versions): a middling week-scale beat
DEFAULT_DAYS = (2, 5, 14)


def step_days(action_name):
    """(lo, typical, hi) days for one event, tolerant of the compiled
    underscore spelling ('provide_aid') and or-branch suffixes."""
    name = str(action_name).replace('_', '-')
    while name and name[-1].isdigit() and '-' in name:
        name = name.rsplit('-', 1)[0]      # strip a compiled _<i> suffix
    return TYPICAL_DAYS.get(name, DEFAULT_DAYS)


def timeline(action_names):
    """Cumulative day estimates, one record per step:
    [{'action', 'lo', 'day', 'hi'}, ...] — 'day' is the running typical
    total, lo/hi the running band."""
    out, lo, typ, hi = [], 0, 0, 0
    for name in action_names:
        dlo, dtyp, dhi = step_days(name)
        lo, typ, hi = lo + dlo, typ + dtyp, hi + dhi
        out.append({'action': str(name), 'lo': lo, 'day': typ, 'hi': hi})
    return out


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
