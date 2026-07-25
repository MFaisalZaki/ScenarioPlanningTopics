"""A scenario: one generated plan, read back as a telling.

This is the ENGINE's half of the model digest — everything derivable
without knowing what the world is about. It reads exactly two shown
predicates, both engine-owned:

  implausibility(Family, Reason, Beat, Weight)   the budget bus
  assumption(Premise)                            abduction's stated premise

Everything else a telling carries — who the protagonist was, why a beat
happened, how a relation reads in prose — is topic vocabulary, and lives
in a Topic's own Scenario subclass. Subclass hooks are `_ledger_extra`
(whole-story fields) and `_beat_extra` (per-beat fields), so a topic
enriches the ledger without restating its generic shape.

A scenario is a realistic telling, not a forecast: it deliberately
carries no probability of happening.
"""

import re


class Scenario:

    def __init__(self, task, plan, shown=None, horizon=None, cost=None):
        """task and plan carry the world and its events; `shown` is the
        solver model's shown symbols, digested HERE — the caller hands
        over the model and the scenario computes what it wants from it.
        `cost` is the model's cost vector (priority-ordered, smaller is
        better), kept for the ledger."""
        self.task = task
        self.plan = plan
        self.horizon = horizon      # the window length in beats
        self.cost = list(cost or [])
        self.shown = list(shown or [])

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

    # --- reading terms ----------------------------------------------------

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
        def row(cells):
            return (indent + '│ ' + ' │ '.join(
                str(c).ljust(w) for c, w in zip(cells, widths)) + ' │')
        def rule(left, mid, right):
            return indent + left + mid.join(
                '─' * (w + 2) for w in widths) + right
        return ([rule('┌', '┬', '┐'), row(headers), rule('├', '┼', '┤')]
                + [row(r) for r in rows] + [rule('└', '┴', '┘')])

    # --- narration --------------------------------------------------------

    def narrate(self):
        """The telling as text. The engine can only list what happened —
        a topic subclass supplies the prose."""
        return '\n'.join(
            f'  {i:>2}. ' + self._base(ai.action.name) + ' ('
            + ', '.join(self.pretty(p) for p in ai.actual_parameters) + ')'
            for i, ai in enumerate(self.plan.actions, 1))
