"""A scenario: one generated plan, read back as a telling. And a
ScenarioSet: the tellings of one run, read back together.

This is the ENGINE's half of the model digest — everything derivable
without knowing what the world is about. It reads exactly four shown
predicates, all engine-owned:

  implausibility(Family, Reason, Beat, Weight)   the budget bus
  assumption(Premise)                            abduction's stated premise
  feature(Axis, Value)                           the diversity read-out
  behaviour(Axis, Value)                         the same, cut to the spread
                                                 axes: this telling's
                                                 fingerprint, which the engine
                                                 bans to get the next one

Everything else a telling carries — who the protagonist was, why a beat
happened, how a relation reads in prose — is topic vocabulary, and lives
in a Topic's own Scenario subclass. Subclass hooks are `_ledger_extra`
(whole-story fields) and `_beat_extra` (per-beat fields), so a topic
enriches the ledger without restating its generic shape; `opening` and
`telling` are the two halves of its voice.

A scenario is a realistic telling, not a forecast: it deliberately
carries no probability of happening.
"""

import re

from clingo import SymbolType


class Scenario:

    def __init__(self, task, plan, model, horizon=None, cost=None):
        """task and plan carry the world and its events; `model` is the
        solver model, digested HERE — the caller hands it over and the
        scenario computes what it wants from its shown symbols.
        `cost` is the model's cost vector (priority-ordered, smaller is
        better), kept for the ledger."""
        self.task = task
        self.plan = plan
        self.horizon = horizon      # the window length in beats
        self.cost = list(cost or [])
        self.optimality_proven = model.optimality_proven
        self.shown = list(model.symbols(shown=True) or [])
        # the spread fingerprint: EVERY behaviour/2 atom — one value per
        # chosen axis; empty when the topic named no spread
        self.behaviour = [s for s in self.shown if s.match('behaviour', 2)]

        # the telling in the solver's own vocabulary: the grounded
        # occurs/2 atoms in story order (scenario-core.lp's `#show
        # occurs/2.`) — for callers that steer the control (bans,
        # assumptions, seed externals), where the atoms must be the
        # solver's own, never respelled from the plan
        self.occurs = sorted((s for s in self.shown if s.match('occurs', 2)),
                             key=lambda s: s.arguments[1].number)

        # the implausibility charges, for the ledger: every
        # (family, reason, beat, weight) the story paid
        self.charges = sorted(
            (str(s.arguments[0]), str(s.arguments[1]),
             s.arguments[2].number, s.arguments[3].number)
            for s in self.shown if s.match('implausibility', 4))

        # the stated premises (abduction.lp): at most one by
        # construction, confessed before the telling
        self.assumptions = [self._term(s.arguments[0])
                            for s in self.shown if s.match('assumption', 1)]

        # the diversity read-out (features.lp and the topic's own):
        # {axis: value}, one value per axis, this telling's coordinates
        # in the space a ScenarioSet spreads across
        self.features = {str(s.arguments[0]): self._value(s.arguments[1])
                         for s in self.shown if s.match('feature', 2)}

    # --- reading terms ----------------------------------------------------

    @staticmethod
    def _value(sym):
        """A feature value as a plain Python scalar: numbers as ints,
        task-vocabulary constants unwrapped and respelled. A compound
        value — a reading that names its participants, mediated(china)
        — renders as name(arg, ...), every argument unwrapped the same
        way."""
        if sym.type == SymbolType.Number:
            return sym.number
        if sym.type == SymbolType.Function and sym.name == 'constant':
            return sym.arguments[0].string.replace('_', '-')
        if sym.type == SymbolType.Function and sym.arguments:
            return (sym.name.replace('_', '-') + '('
                    + ', '.join(str(Scenario._value(a))
                                for a in sym.arguments) + ')')
        return str(sym).strip('"').replace('_', '-')

    @staticmethod
    def _term(term):
        """A compiled term as (name, *args), unwrapping the `constant`
        wrapper the spelling bridge puts round task-vocabulary values
        and respelling underscores back to dashes."""
        args = [(a.arguments[0].string if a.name == 'constant'
                 else str(a)).replace('_', '-')
                for a in term.arguments]
        return (term.name.replace('_', '-'), *args)

    def _base(self, name):
        """Compiled or-branch variants (<base>_<i>) and underscore
        spellings fold back to the lifted action name."""
        return re.sub(r'_\d+$', '', str(name)).replace('_', '-')

    # --- the account ------------------------------------------------------

    def ledger(self):
        """The solve's account, machine-readable: the cost vector, the
        stated premise, the beats, and every implausibility charge the
        story paid — the triage record a run leaves behind. A topic adds
        its own fields through the two hooks below."""
        # the topic's whole-story fields sit right after the cost, so a
        # ledger reads roles-first the way it always has
        return {
            'cost': self.cost,
            **self._ledger_extra(),
            'assumptions': [list(a) for a in self.assumptions],
            'beats': [{'beat': i,
                       'action': self._base(ai.action.name),
                       'args': [str(p) for p in ai.actual_parameters],
                       **self._beat_extra(i)}
                      for i, ai in enumerate(self.plan.actions, 1)],
            'implausibility': [{'family': f, 'reason': r,
                                'beat': t, 'weight': w}
                               for f, r, t, w in self.charges],
        }

    def _ledger_extra(self):
        """Whole-story ledger fields a topic contributes (roles, …)."""
        return {}

    def _beat_extra(self, beat):
        """Per-beat ledger fields a topic contributes (reasons, …)."""
        return {}

    # --- wording helpers (generic; a topic may override) -------------------

    def pretty(self, name):
        """alden -> Alden. A topic overrides for its own spellings."""
        return ' '.join(w.capitalize() for w in str(name).split('-'))

    def _sentence(self, text):
        return text[0].upper() + text[1:] + '.'

    @staticmethod
    def _table(headers, rows, indent='  '):
        """A light monospace box table; no rows -> no table at all."""
        if not rows:
            return []
        cols = list(zip(*([headers] + rows)))
        widths = [max(len(str(c)) for c in col) for col in cols]
        row = lambda cells: (indent + '│ ' + ' │ '.join(
            str(c).ljust(w) for c, w in zip(cells, widths)) + ' │')
        rule = lambda left, mid, right: indent + left + mid.join(
            '─' * (w + 2) for w in widths) + right
        return ([rule('┌', '┬', '┐'), row(headers), rule('├', '┼', '┤')]
                + [row(r) for r in rows] + [rule('└', '┴', '┘')])

    # --- narration --------------------------------------------------------
    #
    # Two halves, because a run may tell MANY stories about ONE world:
    # the opening belongs to the instance and a ScenarioSet states it
    # once, the telling belongs to the scenario and every one gets its
    # own. A topic overrides both; narrate() joins them for the single
    # story that is a set of one.

    def opening(self):
        """The world the story starts from, as text. Instance-level —
        every telling of one run opens on the same board — so the engine,
        which knows no world, has nothing to say: a topic supplies it."""
        return ''

    def telling(self):
        """This story, as text: its premise if it rests on one, its
        beats, and whatever coda the topic gives it. The engine can only
        list what happened — a topic subclass supplies the prose."""
        return '\n'.join(
            f'  {i:>2}. ' + self._base(ai.action.name) + ' ('
            + ', '.join(self.pretty(p) for p in ai.actual_parameters) + ')'
            for i, ai in enumerate(self.plan.actions, 1))

    def narrate(self):
        """The scenario whole: the board it opens on, then the story."""
        return '\n'.join(filter(None, (self.opening(), self.telling())))


class ScenarioSet:
    """What a run generated: the tellings TOGETHER, not a bag of
    unrelated stories.

    One instance, one board, many stories about it — so the things that
    only exist at the level of the set live here. The opening state is
    stated ONCE and the tellings follow it, numbered; and the feature
    table says, axis by axis, how they actually differ, which is the
    only honest answer to "are these really different scenarios?" — the
    spread axes were an ASK, and the table is what the solver delivered.

    It is a sequence first (len, iteration, indexing, truthiness), so a
    caller who wants nothing but the scenarios need not know this class
    exists.
    """

    def __init__(self, scenarios, spread=(), exhausted=False):
        """`spread` is the axes the run asked its tellings to differ on
        (Topic.spread) — the table marks them, since an axis that was
        asked for and an axis that merely happened to vary are not the
        same claim.

        `exhausted` says the enumeration ran the pool dry rather than
        stopping for any other reason, and it is a PROOF: the engine
        sets it only on the solver's own UNSAT, never on a budget that
        expired before a round's first model. The distinction is the
        whole value of the field — a caller reading a short set needs
        to know whether there was nothing left to tell or merely no
        time to tell it, and only one of those is an answer."""
        self.scenarios = list(scenarios)
        self.spread = tuple(spread)
        self.exhausted = bool(exhausted)

    # --- the sequence -----------------------------------------------------

    def __len__(self):
        return len(self.scenarios)

    def __iter__(self):
        return iter(self.scenarios)

    def __getitem__(self, i):
        return self.scenarios[i]

    def __repr__(self):
        spread = ', '.join(self.spread) or 'no spread'
        dry = ', pool dry' if self.exhausted else ''
        return f'<ScenarioSet: {len(self)} scenario(s), {spread}{dry}>'

    # --- the diversity ----------------------------------------------------

    def features(self):
        """{axis: [value, one per telling]} — the whole feature/2
        read-out, transposed. The spread axes come first, in the order
        they were asked for; the rest follow alphabetically."""
        rest = sorted({a for s in self for a in s.features}
                      - set(self.spread))
        return {axis: [s.features.get(axis) for s in self]
                for axis in list(self.spread) + rest}

    def varying(self):
        """The axes the tellings actually differ on — which is not the
        spread asked for: an axis can be raised and still come back
        constant (nothing else the rules admit moved with it), and an
        axis nobody asked for can vary freely as a by-product."""
        return [axis for axis, values in self.features().items()
                if len({str(v) for v in values}) > 1]

    def feature_table(self):
        """The diversity as a table: one row per telling, one column per
        SPREAD axis — the axes the run actually asked its tellings to
        differ on, which is what keeps the table readable when a program
        declares a dozen and the only claim the set is making. The rest
        of the vector is still there to be read (`features`, `varying`);
        it just does not earn a column. Empty text when no spread axis
        reached the model — there is then no difference to claim."""
        wanted = list(filter(lambda e: e in self.spread, self.features()))
        if not self.scenarios or not wanted:
            return ''
        columns = self.features()
        headers = ['Scenario'] + wanted
        rows = [[i] + ['·' if columns[a][i - 1] is None else columns[a][i - 1] for a in wanted] for i in range(1, len(self) + 1)]
        lines = self.scenarios[0]._table(headers, rows)
        return '\n'.join(lines)

    # --- narration --------------------------------------------------------

    def narrate(self):
        """The set as text: the board once, then every telling under its
        own rule, then the feature table. A set of one is just its
        scenario's narration — no numbering, no table, nothing to
        compare it against."""
        if not self.scenarios:
            return ''
        lines = [self.scenarios[0].opening()]
        for i, scenario in enumerate(self.scenarios, 1):
            if len(self) > 1:
                lines.append(f'\n────── scenario {i} of {len(self)} ──────')
            lines.append(scenario.telling())
        if len(self) > 1:
            lines += ['\nHow they differ:', self.feature_table()]
        return '\n'.join(filter(None, lines))

    def ledger(self):
        """The set's account, machine-readable: what was asked of the
        spread, what came back varying, the feature matrix, and every
        telling's own ledger."""
        return {'spread': list(self.spread),
                'varying': self.varying(),
                'features': self.features(),
                'scenarios': [s.ledger() for s in self]}
