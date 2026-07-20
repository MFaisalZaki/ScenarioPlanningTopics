"""A scenario: one generated plan read as a story about the world.

Scenario(task, plan, shown) narrates the plan — the opening state of
the world, then one sentence per event (each led by its strongest
drivenBy reason), and the end-of-window report. The solver model's
shown symbols are digested by the scenario itself: the caller hands
over the model and the scenario computes whatever it wants from it.
A scenario is a realistic story, not a forecast: it deliberately
carries no probability of happening.
"""

import re
from collections import defaultdict


class Scenario:

    # one sentence per event; {0}, {1}, ... are prettified parameters.
    # A (name, arity) key overrides the plain name for domains that
    # changed an action's signature (directed demobilize, cameo-v10)
    TEMPLATES = {
        'demand':           "{0} presses demands on {1}, souring relations",
        'press-demands':    "{0} lays its demands before {1} — an ultimatum on the record",
        'divert':           "facing unrest at home, {0}'s leadership manufactures a dispute with {1} to rally the public",
        'condemn':          "{0} publicly condemns the repression in {1}, and relations sour",
        'condemn-aggression': "{0} condemns {1}'s war on {2}, and relations with {1} sour",
        'threaten':         "{0} issues open threats against {1} — relations turn hostile and channels close",
        'impose-sanctions': "{0} imposes sanctions on {1}, biting into its economy and stoking popular discontent",
        'counter-sanctions': "{0} answers with counter-sanctions on {1} — reciprocity on the record, little material bite",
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
        'liberate':         "{0}'s forces drive {1} out — the occupation is broken",
        'exploit-occupation': "{0} tightens its grip on occupied {1}, draining its economy",
        'withdraw':         "{0} withdraws its forces from {1}",
        'summit':           "{0} and {1} meet at a summit, opening direct channels",
        'consult':          "{0} and {1} open direct talks",
        'mediate':          "{0} steps in to mediate between {1} and {2}, reopening channels",
        'mediate-conflict': "{0} brokers wartime talks between {1} and {2}",
        'ceasefire':        "a ceasefire takes hold between {0} and {1}",
        'surrender':        "its war chest empty, {0} capitulates to {1}",
        'reject-mediation': "{0} walks out of the talks with {1}: mediation collapses",
        'deescalate':       "{0} steps back from confrontation with {1}",
        'deescalate-relief': "{0} steps back from confrontation with {1} and lifts its sanctions; the public mood in {1} settles",
        'concede-demand':   "{0} concedes to {1}'s demands, buying peace at a price",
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

    # why a beat happens, as a leading clause — the drivenBy ledger
    # (motive.lp) spoken. Keyed by reason kind; {0}, {1} are the
    # reason's prettified arguments. Ordered: when a beat carries
    # several reasons, the earliest kind below leads the sentence
    # (one clause only — the strongest reason, not the whole docket)
    # templates that carry their own reason in the sentence — the
    # drivenBy lead is suppressed rather than stacked on top of it
    # ("answering the pressure..., its war chest empty, ..." read as
    # two reasons fighting for one comma)
    EMBEDDED_REASON = {'surrender', 'divert', 'yield-to-pressure',
                       'form-alliance'}

    REASON_PHRASES = {
        'told-pressure':   "answering {0}'s pressure on the record",
        'under-sanctions': "with {0}'s sanctions biting",
        'gunpoint':        "with {0}'s forces massed",
        'standing-claim':  "with {0}'s demands standing on the record",
        'own-campaign':    "winding down its own campaign",
        'occupied':        "striking back at its occupier",
        'against-stake':   "pressing its declared quarrel with {1}",
        'arming-enemy':    "answering {0}'s arming of {1}",
        'ally-solidarity': "standing with {0}",
        'betrayal':        "answering {0}'s betrayal",
        'opportunism':     "pressing its advantage while {1} reels",
        'diversion':       "its own street restive",
        'reciprocity':     "answering {0}'s outstretched hand",
        'occupation':      "under the shadow of the occupation",
        'second-front':    "bleeding on another front",
        'embattled':       "with {1}'s war raging",
        'encircled':       "hemmed in on every side",
        'common-foe':      "with {0} a threat to both",
        'mutual-friend':   "in {0}'s shared orbit",
        'new-leadership':  "with new leadership in {0}",
        'mutual-hurt':     "both hurting and neither winning",
        'told-losses':     "having paid dearly already",
        'treaty-tie':      "inside a standing alliance",
        'trade-tie':       "with the trade relationship on the line",
        'lifeline':        "with a trade lifeline binding them",
        'aid-tie':         "with aid already flowing between them",
        'allys-peace':     "following {0} to the table",
        'reform':          "answering {0}'s reforms",
        'strain':          "hurting at home",
        'stake':           "with the relationship a declared stake",
        'broker-stake':    "holding stakes of its own in {1}",
        'broker-tie':      "trading on its standing tie to {1}",
        'broker-neighbor': "with the war on its doorstep",
        'broker-lifeline': "its own lifeline running through the conflict",
        'broker-crisis':   "stepping into the crisis on stage",
        'record-momentum': "the week's record already warming between them",
        'thread':          "on the strength of what the story has opened",
        # posited premises (assume.lp, --assume runs): last in
        # precedence — a recorded reason always outranks an assumed one
        'quiet-understanding': "under their assumed understanding",
        'domestic-turn':   "true to its assumed new course",
    }
    REASON_ORDER = list(REASON_PHRASES)

    # the stated premise, confessed before the telling (--assume runs)
    ASSUMPTION_PHRASES = {
        'quiet-understanding':
            "a quiet understanding stands between {0} and {1}",
        'domestic-turn':
            "{0}'s government has quietly turned toward calm abroad",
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

    def __init__(self, task, plan, shown=None, horizon=None):
        """task and plan carry the world and its events; `shown` is
        the solver model's shown symbols, digested HERE — the
        net-change report, the roles, the drivenBy reasons, the
        relief truth marks — so the caller hands over the model and
        the scenario computes whatever it wants from it."""
        self.task = task
        self.plan = plan
        self.horizon = horizon      # the window length in beats (beats are
                                    # weeks), for the narration's span word
        shown = list(shown or [])

        # the acted beat numbers, in plan order — gaps are lulls
        # (allowLulls runs only)
        self.beats = sorted(s.arguments[1].number for s in shown
                            if s.match('occurs', 2))

        # net relation changes over the story (report runs only):
        # ('shift', a, b, from, to) / ('gained'|'lost', rel, a, b) /
        # ('dom-gained'|'dom-lost', state, g)
        self.changes = sorted(
            (tuple(a.string for a in s.arguments)
             for s in shown if s.name == 'change'),
            key=lambda c: (c[0] != 'shift', c))

        # the roles: the named protagonist and the opposition cast
        # against it
        self.focal = next((s.arguments[0].string for s in shown
                           if s.match('focalCountry', 1)), None)
        self.antagonists = sorted(s.arguments[0].string for s in shown
                                  if s.match('antagonistCountry', 1))

        # the stated premises (assume.lp, --assume runs): at most one
        # by construction, confessed before the telling
        self.assumptions = []
        for s in shown:
            if not s.match('assumption', 1):
                continue
            term = s.arguments[0]
            args = [(a.arguments[0].string if a.name == 'constant'
                     else str(a)).replace('_', '-')
                    for a in term.arguments]
            self.assumptions.append((term.name.replace('_', '-'), *args))

        # the utility ledger (utility runs only): (country, net
        # delta), winners first
        self.utilities = sorted(
            ((s.arguments[0].string, s.arguments[1].number)
             for s in shown if s.match('utilityShift', 2)),
            key=lambda u: (-u[1], u[0]))

        # the drivenBy ledger: beat -> [(kind, arg, ...), ...],
        # spoken as leading clauses in the telling
        self.reasons = {}
        for s in shown:
            if not s.match('drivenBy', 2):
                continue
            term = s.arguments[1]
            args = [(a.arguments[0].string if a.name == 'constant'
                     else str(a)).replace('_', '-')
                    for a in term.arguments]
            self.reasons.setdefault(s.arguments[0].number, []).append(
                (term.name, *args))

        # beats whose relief actually calmed a standing discontent —
        # the relief template only claims a settled mood when one did
        self.mood_settled = {s.arguments[0].number for s in shown
                             if s.match('moodSettled', 1)}

    def span(self):
        """What the window reads as in prose: beats are weeks, so a
        lone beat tells a week of headlines, the default 5-beat story
        rounds to a month, and ~13 beats tell the quarter."""
        h = self.horizon or 0
        return ('week' if h <= 1 else 'month' if h <= 8 else
                'quarter' if h <= 13 else 'year')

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
        lines = []
        for kind, *args in self.assumptions:
            phrase = self.ASSUMPTION_PHRASES.get(kind)
            if phrase:
                lines.append('This scenario rests on one assumption: '
                             + phrase.format(*map(self.pretty, args))
                             + '.')
        lines.append('The world today:')
        lines += [f'  - {p}' for p in self._setting()]
        lines.append('The story:')
        beats = (self.beats if len(self.beats) == len(self.plan.actions)
                 else range(1, len(self.plan.actions) + 1))
        last_beat = 0
        prev_reason = None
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
            if base == 'deescalate-relief' and beat not in self.mood_settled:
                text = ("{0} steps back from confrontation with {1} "
                        "and lifts its sanctions")
            text = text.format(*params)
            # one clause per beat, and never the SAME clause twice
            # running: a campaign speaks its reason once, then holds
            # its tongue until the reason changes
            reason = (None if base in self.EMBEDDED_REASON
                      else self._reason_clause(beat))
            if reason and reason != prev_reason:
                text = f'{reason}, {text}'
            prev_reason = reason
            lines.append(f'  {t:>2}. ' + self._sentence(text))
        if self.focal:
            line = (f'The {self.span()} belongs to '
                    f'{self.pretty(self.focal)}.')
            if self.antagonists:
                line += (' Opposite it: '
                         + ', '.join(self.pretty(a)
                                     for a in self.antagonists) + '.')
            lines.append(line)
        if self.changes:
            lines.append('What changed:')
            lines += ['  - ' + self._change_phrase(c) for c in self.changes]
        if self.utilities:
            lines.append('Winners and losers:')
            lines += [f'  - {self.pretty(c)}: {d:+d}'
                      for c, d in self.utilities]
        return '\n'.join(lines)

    def _reason_clause(self, beat):
        """The strongest drivenBy reason of a beat as a leading
        clause, or None — one clause, not the docket."""
        best = None
        for kind, *args in self.reasons.get(beat, []):
            kind = kind.replace('_', '-')
            if kind not in self.REASON_PHRASES:
                continue
            rank = self.REASON_ORDER.index(kind)
            if best is None or rank < best[0]:
                best = (rank, kind, args)
        if best is None:
            return None
        _, kind, args = best
        return self.REASON_PHRASES[kind].format(*map(self.pretty, args))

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
