"""A scenario: one generated plan read as a story about the world.

Scenario(task, plan, surprise) narrates the plan — the opening state of
the world, then one sentence per event. `surprise` is the solver-side
cost of the story's optimal model (the total -100*log10 likelihood
against the observed record: the solver computes the probability, so
nothing recomputes it here; probability = 10^(-surprise/100)).
"""

import re
from collections import defaultdict


class Scenario:

    # one sentence per event; {0}, {1}, ... are prettified parameters.
    # A (name, arity) key overrides the plain name for domains that
    # changed an action's signature (directed demobilize, cameo-v10)
    TEMPLATES = {
        'demand':           "{0} presses demands on {1}, souring relations",
        'divert':           "facing unrest at home, {0}'s leadership manufactures a dispute with {1} to rally the public",
        'condemn':          "{0} publicly condemns the repression in {1}, and relations sour",
        'condemn-aggression': "{0} condemns {1}'s war on {2}, and relations with {1} sour",
        'threaten':         "{0} issues open threats against {1} — relations turn hostile and channels close",
        'impose-sanctions': "{0} imposes sanctions on {1}, biting into its economy and stoking popular discontent",
        'sanction-dependent': "{0} cuts off {1}, weaponizing a trade tie {1} cannot afford to lose",
        'sanction-supplier': "{0} sanctions {1}, its own economic lifeline, paying a premium to cut a tie it depends on",
        'mobilize':         "{0} masses forces against {1}",
        'sustain-ally':     "{0} keeps aid flowing to {1}, funding its front against {2}",
        ('demobilize', 2):  "{0} stands down the forces it had massed against {1}",
        'back-ally':        "{0} comes to the defense of its ally {2}, turning openly hostile toward {1}",
        'join-war':         "{0} enters the war at {2}'s side, opening a new front against {1}",
        'attack':           "{0}'s forces cross the border into {1}: open war",
        'strike':           "{0} launches long-range strikes against {1}: open war",
        'offensive':        "{0} presses a sustained offensive against {1}",
        'occupy':           "{0}'s troops move in: {1} is under occupation",
        'withdraw':         "{0} withdraws its forces from {1}",
        'consult':          "{0} and {1} open direct talks",
        'mediate':          "{0} steps in to mediate between {1} and {2}, reopening channels",
        'mediate-conflict': "{0} brokers wartime talks between {1} and {2}",
        'ceasefire':        "a ceasefire takes hold between {0} and {1}",
        'surrender':        "its war chest empty, {0} capitulates to {1}",
        'reject-mediation': "{0} walks out of the talks with {1}: mediation collapses",
        'deescalate':       "{0} steps back from confrontation with {1}",
        'negotiate':        "{0} and {1} talk their dispute back down to normal relations",
        'provide-aid':      "{0} extends aid to {1}, drawing the two closer",
        'forge-ties':       "{0} and {1} deepen their economic ties, becoming trading partners",
        'form-alliance':    "{0} and {1}, both menaced by {2}, seal a formal alliance",
        'defect-to':        "{0} abandons its alliance with {1} and aligns with {2} instead",
        'renounce-alliance': "{0} formally renounces its alliance with {1}",
        'skirmish':         "{0} and {1} clash along their border — a skirmish, short of open war",
        'expel-diplomats':  "{0} expels {1}'s diplomats, closing the channels between them",
        'arm-ally':         "{0} arms {1} against {2}, putting it on a war footing",
        'protest':          "protests break out across {1}",
        'rise-up':          "the protests in {1} boil over into open uprising",
        'yield-to-pressure': "under pressure from the streets, {0} accepts a ceasefire with {1}",
        'crackdown':        "{0} cracks down on the protests",
        'crush-uprising':   "{0} crushes the uprising by force",
        'concede':          "{0} concedes to the protesters and enacts reforms",
        'ease-repression':  "{0} eases its grip, lifting the repression",
        'backslide':        "{0} rolls back its reforms, and old grievances return",
        'government-falls': "the government of {0} falls; a new leadership promises reform",
        'demobilize':       "{0} stands down from its war footing",
        'recover':          "{0} turns to rebuilding at home",
        'lift-sanctions':   "{0} lifts its sanctions on {1}",
        'cut-aid':          "{0} cuts off its aid to {1}",
        'reward-reform':    "{0} lifts its sanctions on {1}, rewarding the reforms",
    }

    # opening-state phrasings for the dynamic relations
    SYMMETRIC_PHRASES = {
        'tense':       'relations between {0} and {1} are tense',
        'hostile':     '{0} and {1} are openly hostile',
        'in-conflict': '{0} and {1} are at war',
        'partners':    '{0} and {1} are trading partners',
        'talks':       '{0} and {1} have open channels',
        'allied':      '{0} and {1} are allies',
    }
    DIRECTED_PHRASES = {
        'sanctions': '{0} has sanctions on {1}',
        'aid':       '{0} is providing aid to {1}',
        'occupies':  '{0} occupies {1}',
    }

    # how a net relation change reads in the end-of-story report
    # ({0}/{1} prettified; symmetric pairs join with '/', directed '->')
    CHANGE_PHRASES = {
        ('gained', 'partners'):  '{0} / {1}: trade ties forged',
        ('lost', 'partners'):    '{0} / {1}: trade ties severed',
        ('gained', 'talks'):     '{0} / {1}: channels opened',
        ('lost', 'talks'):       '{0} / {1}: channels cut',
        ('gained', 'sanctions'): '{0} -> {1}: sanctions imposed',
        ('lost', 'sanctions'):   '{0} -> {1}: sanctions lifted',
        ('gained', 'aid'):       '{0} -> {1}: aid begins to flow',
        ('lost', 'aid'):         '{0} -> {1}: aid cut off',
        ('gained', 'mobilized'): '{0} -> {1}: forces massed',
        ('lost', 'mobilized'):   '{0} -> {1}: forces stood down',
        ('gained', 'allied'):    '{0} / {1}: alliance formed',
        ('lost', 'allied'):      '{0} / {1}: alliance broken',
        ('gained', 'occupies'):  '{0} -> {1}: territory occupied',
        ('lost', 'occupies'):    '{0} -> {1}: the occupation ends',
    }

    # how a net domestic change reads in the report ({0} is the country)
    DOMESTIC_PHRASES = {
        ('dom-gained', 'discontent'): 'popular discontent rises in {0}',
        ('dom-lost', 'discontent'):   'the public mood in {0} settles',
        ('dom-gained', 'protesting'): 'protests grip {0}',
        ('dom-lost', 'protesting'):   'the protests in {0} subside',
        ('dom-gained', 'repressed'):  '{0} turns to repression',
        ('dom-lost', 'repressed'):    'the repression in {0} is lifted',
        ('dom-gained', 'uprising'):   'open uprising in {0}',
        ('dom-lost', 'uprising'):     'the uprising in {0} is over',
        ('dom-gained', 'reformed'):   '{0} enacts reforms',
        ('dom-lost', 'reformed'):     "{0}'s reforms are rolled back",
    }

    # full country names that take the definite article in prose
    ARTICLE_NAMES = {'United States', 'United Kingdom', 'Netherlands',
                     'Philippines'}

    def __init__(self, task, plan, surprise=None, changes=None,
                 focal=None, utilities=None, beats=None, horizon=None):
        self.focal = focal          # the solver-elected protagonist (elect
                                    # runs — the standing default: the country
                                    # whose standing most plausibly changed)
        self.utilities = utilities or []    # the utility ledger (utility
                                            # runs only): (country, net
                                            # delta), winners first
        self.task = task
        self.plan = plan
        self.surprise = surprise    # solver cost: -100*log10 of the story's
                                    # likelihood — beat-level against the
                                    # observed record, or, under outcome
                                    # pricing, the window outcome's
        self.changes = changes or []    # net relation changes over the story
                                        # (report runs only): ('shift', a, b,
                                        # from, to) / ('gained'|'lost', rel, a, b)
        self.beats = beats or []    # the acted beat numbers, in plan order —
                                    # gaps are lulls (allowLulls runs only)
        self.horizon = horizon      # the window length in beats (beats are
                                    # weeks), for the narration's span word

    def span(self):
        """What the window reads as in prose: the default 5-beat story
        tells a week of headlines; longer horizons read as their
        calendar span (beats are weeks)."""
        h = self.horizon or 0
        return 'week' if h <= 6 else 'month' if h <= 9 else 'quarter'

    def probability(self):
        """The story's likelihood, decoded from the solver's cost —
        clamped at 1: a breadth bonus (focal.lp) can push the model
        cost negative, and then the number is a conviction score, not
        a pure likelihood."""
        if self.surprise is None:
            return None
        return min(10 ** (-self.surprise / 100), 1.0)

    # --- wording helpers --------------------------------------------------

    def pretty(self, name):
        """alden -> Alden, united-states -> the United States,
        borvia-pop -> Borvia's population."""
        name = str(name)
        if name.endswith('-pop'):
            return self.pretty(name[:-4]) + "'s population"
        full = ' '.join(w.capitalize() for w in name.split('-'))
        return 'the ' + full if full in self.ARTICLE_NAMES else full

    def _base(self, name):
        """Compiled or-branch variants (<base>_<i>) and underscore
        spellings fold back to the lifted action name."""
        return re.sub(r'_\d+$', '', str(name)).replace('_', '-')

    def _sentence(self, text):
        return text[0].upper() + text[1:] + '.'

    # --- narration ----------------------------------------------------------

    def narrate(self):
        """The scenario as text: the opening state of the world, one
        sentence per event, and — on focal runs — where the relations
        stand at the end against the opening."""
        lines = ['The world today:']
        lines += [f'  - {p}' for p in self._setting()]
        lines.append('The story:')
        beats = (self.beats if len(self.beats) == len(self.plan.actions)
                 else range(1, len(self.plan.actions) + 1))
        last_beat = 0
        for t, (beat, ai) in enumerate(zip(beats, self.plan.actions), 1):
            gap = beat - last_beat - 1
            if gap > 0:      # an interior lull (allowLulls runs only)
                lines.append('      — a quiet week passes' if gap == 1
                             else f'      — {gap} quiet weeks pass')
            last_beat = beat
            params = [self.pretty(p) for p in ai.actual_parameters]
            base = self._base(ai.action.name)
            text = (self.TEMPLATES.get((base, len(params)))
                    or self.TEMPLATES.get(
                        base, base + ' (' + ', '.join(params) + ')'))
            lines.append(f'  {t:>2}. ' + self._sentence(text.format(*params)))
        if self.focal:
            lines.append(f'The {self.span()} belongs to '
                         f'{self.pretty(self.focal)}.')
        if self.changes:
            lines.append('What changed:')
            lines += ['  - ' + self._change_phrase(c) for c in self.changes]
        if self.utilities:
            lines.append('Winners and losers:')
            lines += [f'  - {self.pretty(c)}: {d:+d}'
                      for c, d in self.utilities]
        return '\n'.join(lines)

    def _change_phrase(self, change):
        """One net relation change as a report line."""
        if change[0] == 'shift':
            _, a, b, frm, to = change
            line = (f'{self.pretty(a)} / {self.pretty(b)}: '
                    f'{frm.replace("-", " ")} -> {to.replace("-", " ")}')
            return line + (' (war)' if to == 'in-conflict' else '')
        if change[0] in ('dom-gained', 'dom-lost'):
            kind, state, g = change
            return self.DOMESTIC_PHRASES[(kind, state)].format(self.pretty(g))
        kind, rel, a, b = change
        return self.CHANGE_PHRASES[(kind, rel)].format(
            self.pretty(a), self.pretty(b))

    def _setting(self):
        """Plain phrases for the dynamic opening state. Static traits
        (adjacent, allied, dependent, ...) are scenario-invariant and
        stay out of the telling."""
        by_fluent, econ = defaultdict(list), {}
        for expr, val in self.task.explicit_initial_values.items():
            args = [str(a) for a in expr.args]
            if expr.fluent().name == 'economy':
                econ[args[0]] = val
            elif val.is_true():
                by_fluent[expr.fluent().name].append(args)

        phrases, seen = [], set()
        for name, phrase in self.SYMMETRIC_PHRASES.items():
            for args in by_fluent.get(name, []):
                pair = tuple(sorted(args))   # one phrase per symmetric pair
                if (name, pair) in seen:
                    continue
                seen.add((name, pair))
                phrases.append(phrase.format(*map(self.pretty, pair)))
        for name, phrase in self.DIRECTED_PHRASES.items():
            for args in by_fluent.get(name, []):
                phrases.append(phrase.format(*map(self.pretty, args)))
        for args in by_fluent.get('mobilized', []):
            phrases.append(
                f'{self.pretty(args[0])} has forces massed against '
                f'{self.pretty(args[1])}' if len(args) == 2 else
                f'{self.pretty(args[0])} is on a war footing')
        for args in by_fluent.get('discontent', []):
            phrases.append(
                f'popular discontent simmers in {self.pretty(args[1])}')
        if econ:
            phrases.append('economies: ' + ', '.join(
                f'{self.pretty(c)} {v}' for c, v in sorted(econ.items())))
        return phrases
