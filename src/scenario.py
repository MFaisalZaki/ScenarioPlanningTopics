"""A scenario: one generated plan read as a story about the world.

Scenario(task, plan, penalties, signature) wraps one plan — plus the
plausibility penalties and the behaviour signature its model carried
(both from ASPScenarioGenerator.scenarios, both optional) — with the
questions an analyst asks of it:

  narrate()              the story as text — where the world starts,
                         what the run was asked for, and what happens,
                         one sentence per event
  probability(events)    how likely the story is against an observed
                         GDELT event record (the events dict comes from
                         GdeltGrounder.event_frequencies())
  score(events)          probability and penalties folded into one
                         length-normalized realism rank
  end_state()            the behaviour signature as the one-line
                         summary a scenario is named by
"""

import math
import re
from collections import defaultdict

from gdelt_grounding import GdeltGrounder


class Scenario:

    # one sentence per event; {0}, {1}, ... are prettified parameters
    TEMPLATES = {
        'demand':           "{0} presses demands on {1}, souring relations",
        'divert':           "facing unrest at home, {0}'s leadership manufactures a dispute with {1} to rally the public",
        'condemn':          "{0} publicly condemns the repression in {1}, and relations sour",
        'threaten':         "{0} issues open threats against {1} — relations turn hostile and channels close",
        'impose-sanctions': "{0} imposes sanctions on {1}, biting into its economy and stoking popular discontent",
        'sanction-dependent': "{0} cuts off {1}, weaponizing a trade tie {1} cannot afford to lose",
        'sanction-supplier': "{0} sanctions {1}, its own economic lifeline, paying a premium to cut a tie it depends on",
        'mobilize':         "{0} mobilizes, citing its standoff with {1}",
        'back-ally':        "{0} comes to the defense of its ally {2}, turning openly hostile toward {1}",
        'join-war':         "{0} enters the war at {2}'s side, opening a new front against {1}",
        'attack':           "{0}'s forces cross the border into {1}: open war",
        'strike':           "{0} launches long-range strikes against {1}: open war",
        'offensive':        "{0} presses a sustained offensive against {1}",
        'consult':          "{0} and {1} open direct talks",
        'mediate':          "{0} steps in to mediate between {1} and {2}, reopening channels",
        'mediate-conflict': "{0} brokers wartime talks between {1} and {2}",
        'ceasefire':        "a ceasefire takes hold between {0} and {1}",
        'deescalate':       "{0} steps back from confrontation with {1}",
        'negotiate':        "{0} and {1} talk their dispute back down to normal relations",
        'provide-aid':      "{0} extends aid to {1}, drawing the two closer",
        'forge-ties':       "{0} and {1} deepen their economic ties, becoming trading partners",
        'protest':          "protests break out across {1}",
        'crackdown':        "{0} cracks down on the protests",
        'concede':          "{0} concedes to the protesters and enacts reforms",
        'demobilize':       "{0} stands down from its war footing",
        'recover':          "{0} turns to rebuilding at home",
        'lift-sanctions':   "{0} lifts its sanctions on {1}",
    }

    # how each action reads in the news feed: (CAMEO top-level root, the
    # parameter positions visible in the feed, whether the event is
    # mutual — mutual events carry no direction, so both orientations of
    # the pair count). attack/strike/join-war all read as root-19 war
    # events; every sanction variant is root 17.
    OBSERVABLE = {
        'demand':            ('10', [0, 1],    False),
        'divert':            ('10', [0, 1],    False),
        'condemn':           ('11', [0, 1],    False),
        'threaten':          ('13', [0, 1],    False),
        'impose-sanctions':  ('17', [0, 1],    False),
        'sanction-dependent': ('17', [0, 1],   False),
        'sanction-supplier': ('17', [0, 1],    False),
        'mobilize':          ('15', [0],       False),
        'back-ally':         ('15', [0, 1],    False),
        'attack':            ('19', [0, 1],    False),
        'strike':            ('19', [0, 1],    False),
        'join-war':          ('19', [0, 1],    False),
        'offensive':         ('19', [0, 1],    False),
        'consult':           ('04', [0, 1],    True),
        'mediate':           ('04', [0, 1, 2], True),
        'mediate-conflict':  ('04', [0, 1, 2], True),
        'ceasefire':         ('08', [0, 1],    True),
        'deescalate':        ('08', [0, 1],    True),
        'negotiate':         ('05', [0, 1],    True),
        'provide-aid':       ('07', [0, 1],    False),
        'forge-ties':        ('06', [0, 1],    True),
        'protest':           ('14', [1],       False),   # domestic: country only
        'crackdown':         ('17', [0],       False),
        'concede':           ('08', [0],       False),
        'demobilize':        ('08', [0],       False),
        'recover':           ('06', [0],       False),
        'lift-sanctions':    ('08', [0, 1],    False),
    }

    # opening-state phrasings for the dynamic relations
    SYMMETRIC_PHRASES = {
        'tense':       'relations between {0} and {1} are tense',
        'hostile':     '{0} and {1} are openly hostile',
        'in-conflict': '{0} and {1} are at war',
        'partners':    '{0} and {1} are trading partners',
        'talks':       '{0} and {1} have open channels',
    }
    DIRECTED_PHRASES = {
        'sanctions': '{0} has sanctions on {1}',
        'aid':       '{0} is providing aid to {1}',
    }

    # full country names that take the definite article in prose
    ARTICLE_NAMES = {'United States', 'United Kingdom', 'Netherlands',
                     'Philippines'}

    def __init__(self, task, plan, question=None, penalties=(),
                 signature=frozenset(), behaviour=frozenset()):
        self.task = task
        self.plan = plan
        self.question = question              # the focal dyad this story
                                              # elected (or was pinned) to
                                              # answer, as PDDL names
        self.penalties = list(penalties)      # [(reason, step, weight), ...]
        self.signature = frozenset(signature) # fine-grained sig* atom strings
        self.behaviour = frozenset(behaviour) # behaviourClass/1 atom strings —
                                              # the coarse stance-change class:
                                              # equal sets = same scenario

    # --- wording helpers --------------------------------------------------

    @classmethod
    def pretty(cls, name):
        """alden -> Alden, united-states -> the United States,
        borvia-pop -> Borvia's population."""
        name = str(name)
        if name.endswith('-pop'):
            return cls.pretty(name[:-4]) + "'s population"
        full = ' '.join(w.capitalize() for w in name.split('-'))
        return 'the ' + full if full in cls.ARTICLE_NAMES else full

    @staticmethod
    def _base(name):
        """Compiled or-branch variants (<base>_<i>) and underscore
        spellings fold back to the lifted action name."""
        return re.sub(r'_\d+$', '', str(name)).replace('_', '-')

    @staticmethod
    def _sentence(text):
        return text[0].upper() + text[1:] + '.'

    # --- narration ----------------------------------------------------------

    def narrate(self):
        """The scenario as text: the opening state of the world, the
        goal, then one sentence per event."""
        lines = ['The world today:']
        lines += [f'  - {p}' for p in self._setting()]
        if self.question:
            lines.append('The question: whither {} and {}?'.format(
                *map(self.pretty, self.question)))
        goals = self.task.goals
        lines.append('The goal: ' + ('; '.join(str(g) for g in goals)
                                     if goals else 'open-ended — no fixed '
                                     'goal; this is one admissible future.'))
        lines.append('The story:')
        for t, ai in enumerate(self.plan.actions, 1):
            params = [self.pretty(p) for p in ai.actual_parameters]
            text = self.TEMPLATES.get(
                self._base(ai.action.name),
                self._base(ai.action.name) + ' (' + ', '.join(params) + ')')
            lines.append(f'  {t:>2}. ' + self._sentence(text.format(*params)))
        return '\n'.join(lines)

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
            phrases.append(f'{self.pretty(args[0])} is on a war footing')
        for args in by_fluent.get('discontent', []):
            phrases.append(
                f'popular discontent simmers in {self.pretty(args[1])}')
        if econ:
            phrases.append('economies: ' + ', '.join(
                f'{self.pretty(c)} {v}' for c, v in sorted(econ.items())))
        return phrases

    # --- probability ----------------------------------------------------------

    def probability(self, event_counts, smoothing=20):
        """Relative likelihood of the story against an observed event
        record ({(actor, target, root): count}, from GdeltGrounder.
        event_frequencies()): the product over steps of the smoothed
        share of the acting pair's observed events that match the step's
        CAMEO class. Use it to RANK scenarios of the same horizon — it
        is not a calibrated probability. `smoothing` is the Laplace
        prior (~ the number of CAMEO roots), so event classes the window
        never showed keep a small nonzero chance. Mediation trios are
        scored on the mediator and the first party."""
        totals = defaultdict(int)
        for (a, b, _), n in event_counts.items():
            totals[(a, b)] += n

        p = 1.0
        for ai in self.plan.actions:
            root, idxs, mutual = self.OBSERVABLE[self._base(ai.action.name)]
            params = [str(x) for x in ai.actual_parameters]
            actors = [GdeltGrounder.to_code(params[i]) for i in idxs[:2]]
            a, b = actors[0], actors[-1]    # domestic events key as (a, a)
            n = event_counts.get((a, b, root), 0)
            total = totals.get((a, b), 0)
            if mutual and a != b:
                n += event_counts.get((b, a, root), 0)
                total += totals.get((b, a), 0)
            p *= (n + 1) / (total + smoothing)
        return p

    def score(self, event_counts, penalty_weight=0.4):
        """Length-normalized realism: the log-likelihood of the story
        against the observed event record minus the plausibility
        penalties, per beat — stories of different lengths compare
        fairly. Use it to RANK scenarios, like probability()."""
        n = max(len(self.plan.actions), 1)
        logp = math.log10(self.probability(event_counts))
        return (logp - penalty_weight * sum(w for _, _, w in self.penalties)) / n

    @classmethod
    def event_cost_facts(cls, task, smoothing=20, scale=100):
        """The observed event record (task.event_record, set by
        GdeltGrounder.ground) compiled into eventCost/4 facts for
        likelihood.lp: the integer surprise -scale*log10(smoothed share)
        of each event class on each acting pair — the same number
        probability() multiplies per step, so the solver's surprise
        floor and the Python ranking agree. Keys mirror how the
        encoding binds them: the lifted action name and the event's
        first two parameters (its only one, twice, for solo events)."""
        record = getattr(task, 'event_record', None)
        if not record:
            return ''
        totals = defaultdict(int)
        for (a, b, _), n in record.items():
            totals[(a, b)] += n

        def w(a, b, root, mutual):
            ca, cb = GdeltGrounder.to_code(a), GdeltGrounder.to_code(b)
            n = record.get((ca, cb, root), 0)
            total = totals.get((ca, cb), 0)
            if mutual and ca != cb:
                n += record.get((cb, ca, root), 0)
                total += totals.get((cb, ca), 0)
            return round(-scale * math.log10((n + 1) / (total + smoothing)))

        countries = [str(o.name) for o in task.objects(task.user_type('country'))]
        pop_of = {str(e.args[1]): str(e.args[0])
                  for e, v in task.explicit_initial_values.items()
                  if e.fluent().name == 'population-of' and v.is_true()}

        def fact(base, p0, p1, weight):
            return (f'eventCost("{base.replace("-", "_")}", '
                    f'constant("{p0.replace("-", "_")}"), '
                    f'constant("{p1.replace("-", "_")}"), {weight}).')

        lines = []
        for base, (root, idxs, mutual) in cls.OBSERVABLE.items():
            if idxs[:2] == [0, 1]:           # dyadic: scored on the acting pair
                lines += [fact(base, a, b, w(a, b, root, mutual))
                          for a in countries for b in countries if a != b]
            elif base == 'mobilize':         # scored domestic, aimed anywhere
                lines += [fact(base, a, t, w(a, a, root, False))
                          for a in countries for t in countries if a != t]
            elif base == 'protest':          # (group, country), scored domestic
                lines += [fact(base, pop_of[g], g, w(g, g, root, False))
                          for g in countries if g in pop_of]
            elif base in ('crackdown', 'concede'):   # (country, group)
                lines += [fact(base, g, pop_of[g], w(g, g, root, False))
                          for g in countries if g in pop_of]
            else:                            # demobilize, recover: solo actor
                lines += [fact(base, c, c, w(c, c, root, False))
                          for c in countries]
        return '\n'.join(lines)

    # --- end state -------------------------------------------------------

    def end_state(self):
        """The behaviour signature as an analyst's one-line summary —
        the named end state the scenario runs to."""
        phrases = []
        for atom in sorted(self.signature):
            names = [n.replace('_', ' ')
                     for n in re.findall(r'constant\("([^"]+)"\)', atom)]
            if atom.startswith('sigLevel') and 'neutral' not in atom:
                level = re.findall(r'"(neutral|tense|hostile|in_conflict)"', atom)[0]
                phrases.append(f'{names[0]}-{names[1]} {level.replace("_", " ")}')
            elif atom.startswith('sigWar'):
                phrases.append('new war entered')
            elif atom.startswith('sigDomestic'):
                phrases.append(f'{names[0]} {atom.rsplit(",", 1)[1].rstrip(")")}')
            elif atom.startswith('sigMobilized'):
                phrases.append(f'{names[0]} on war footing')
            elif atom.startswith('sigEconTrend'):
                phrases.append(f'{names[0]} economy {atom.rsplit(",", 1)[1].rstrip(")")}')
            elif atom.startswith('sigNewTie'):
                phrases.append(f'{names[0]}-{names[1]} new trade ties')
            elif atom.startswith('sigCutTie'):
                phrases.append(f'{names[0]}-{names[1]} ties severed')
            elif atom.startswith('sigEnd'):
                phrases.append('settled' if 'settled' in atom else 'open at horizon')
        return '; '.join(phrases)
