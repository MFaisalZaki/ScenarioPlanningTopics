"""The toy topic's voice: a solved model read back as trade-press prose.

The counterpart of `examples/cameo/narration.py`, at a fraction of the
size — which is the point. A topic's voice is as elaborate as it wants to
be: CAMEO carries 50-odd templates, a reason ledger and opening-state
tables; this one carries seven sentences and a share table.

The engine's half of the digest — the cost vector, the
`implausibility/4` charges, the stated premise, the ledger's shape — is
inherited from `polyscene.Scenario`.
"""

from polyscene import Scenario


class ToyScenario(Scenario):

    # one sentence per beat; {0} is the actor, {1} the target
    TEMPLATES = {
        'poach':     "{0} poaches {1}'s people, taking a bite out of its share",
        'undercut':  "{0} undercuts {1} on price, and the two settle into open rivalry",
        'smear':     "{0} briefs against {1} in the trade press — the gloves are off",
        'price_war': "{0} takes the fight to margin: an open price war with {1}",
        'takeover':  "{0} launches a hostile bid for {1}",
        'co_market': "{0} and {1} run a joint campaign, and both come out ahead",
        'partner':   "{0} and {1} sign a formal partnership",
    }

    # how a standing relation reads in the opening board
    STANDING = {
        'feud':     'in open rivalry',
        'pricewar': 'in a price war',
        'allied':   'partners',
        'talks':    'talking',
    }

    def __init__(self, task, plan, model, horizon=None, cost=None):
        # super() digests the model (cost, charges, premise, features)
        # into self.shown; only the role read-back is this topic's
        super().__init__(task, plan, model, horizon=horizon, cost=cost)
        self.protagonist = next((s.arguments[0].string for s in self.shown
                                 if s.match('protagonistFirm', 1)), None)
        self.antagonist = next((s.arguments[0].string for s in self.shown
                                if s.match('antagonistFirm', 1)), None)

    def _ledger_extra(self):
        return {'protagonist': self.protagonist,
                'antagonist': self.antagonist}

    def opening(self):
        """The board every telling of this run opens on: who holds what
        share, and who is already at odds with whom."""
        shares, standing = {}, []
        for expr, val in self.task.explicit_initial_values.items():
            args = [str(a) for a in expr.args]
            name = expr.fluent().name
            if name == 'share':
                shares[args[0]] = int(str(val))
            elif val.is_true() and name in self.STANDING and args[0] < args[1]:
                standing.append((self.pretty(args[0]), self.STANDING[name],
                                 self.pretty(args[1])))

        lines = ['The market today:']
        lines += self._table(('Firm', 'Share'),
                             [(self.pretty(f), s) for f, s in sorted(shares.items())])
        for a, how, b in sorted(standing):
            lines.append(f'  {a} and {b} are {how}.')
        if not standing:
            lines.append('  (no standing rivalries or partnerships)')
        return '\n'.join(lines)

    def telling(self):
        """The quarter, one sentence per beat."""
        lines = []
        for kind, *args in self.assumptions:
            lines.append('This scenario rests on one assumption: '
                         + f'{kind} ' + ' and '.join(map(self.pretty, args)) + '.')

        lines.append('The story:')
        for beat, ai in enumerate(self.plan.actions, 1):
            params = [self.pretty(p) for p in ai.actual_parameters]
            base = self._base(ai.action.name).replace('-', '_')
            text = (self.TEMPLATES.get(base)
                    or base + ' (' + ', '.join(params) + ')').format(*params)
            lines.append(f'  {beat:>2}. ' + self._sentence(text))

        if self.protagonist:
            line = f"It was {self.pretty(self.protagonist)}'s quarter."
            if self.antagonist:
                line += f' Opposite it: {self.pretty(self.antagonist)}.'
            lines.append(line)
        return '\n'.join(lines)
