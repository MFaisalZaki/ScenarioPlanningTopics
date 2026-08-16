"""The CAMEO topic's voice: a solved model read back as news prose.

`CameoScenario` narrates a telling in the engine's two halves —
`opening()`, the state of the world the window starts from (stated once
for a whole ScenarioSet), and `telling()`, one sentence per event (each
led by its strongest `drivenBy` reason) closing on the end-of-window
report that names whose window it was.

Everything here is topic vocabulary. The engine's half of the digest —
the cost vector, the `implausibility/4` charges, the stated premise, the
ledger's shape — is inherited from `polyscene.Scenario`; this class adds
what only geopolitics knows: the roles (`focalCountry` and its cast),
the `drivenBy` ledger geopolitics.lp writes, and the prose.

A scenario is a realistic story, not a forecast: it deliberately carries
no probability of happening.
"""

import re
from collections import defaultdict

from polyscene import Scenario


class CameoScenario(Scenario):

    # one sentence per event; {0}, {1}, ... are prettified parameters.
    # A (name, arity) key overrides the plain name for domains that
    # changed an action's signature (directed demobilize, cameo-v10)
    TEMPLATES = {
        'demand':           "{0} presses demands on {1}, souring relations",
        'press-demands':    "{0} lays its demands before {1} — an ultimatum on the record",
        'divert':           "facing unrest at home, {0}'s leadership manufactures a dispute with {1} to rally the public",
        'condemn':          "{0} publicly condemns the repression in {1}, and relations sour",
        'condemn-aggression': "{0} condemns {1}'s war on {2}, and relations with {1} sour",
        'open-investigation': "{0} opens a formal investigation into {1}'s war on {2}, and relations with {1} sour",
        'threaten':         "{0} issues open threats against {1} — relations turn hostile and channels close",
        'impose-sanctions': "{0} imposes sanctions on {1}, biting into its economy and stoking popular discontent",
        'counter-sanctions': "{0} answers with counter-sanctions on {1} — reciprocity on the record, little material bite",
        'sanction-dependent': "{0} cuts off {1}, weaponizing a trade tie {1} cannot afford to lose",
        'sanction-supplier': "{0} sanctions {1}, its own economic lifeline, paying a premium to cut a tie it depends on",
        'targeted-sanctions': "{0} levies targeted sanctions on {1} — measures aimed at elites, the trade left flowing",
        'mobilize':         "{0} masses forces against {1}",
        'sustain-ally':     "{0} keeps aid flowing to {1}, funding its front against {2}",
        ('demobilize', 2):  "{0} stands down the forces it had massed against {1}",
        'back-ally':        "{0} comes to the defense of its ally {2}, turning openly hostile toward {1}",
        'join-war':         "{0} enters the war at {2}'s side, opening a new front against {1}",
        'attack':           "{0}'s forces cross the border into {1}: open war",
        'strike':           "{0} launches long-range strikes against {1}: open war",
        'offensive':        "{0} presses a sustained offensive against {1}",
        'atrocity':         "{0}'s forces carry out mass violence against {1}'s population — an atrocity on the record",
        'occupy':           "{0}'s troops move in: {1} is under occupation",
        'liberate':         "{0}'s forces drive {1} out — the occupation is broken",
        'exploit-occupation': "{0} tightens its grip on occupied {1}, draining its economy",
        'withdraw':         "{0} withdraws its forces from {1}",
        'withdraw-relief':  "{0} withdraws its forces from {1}, and the occupied public stands down",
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
        'concede-under-duress': "{0} concedes to {1}'s demands, buying its way back from open hostility",
        'negotiate':        "{0} and {1} talk their dispute back down to normal relations",
        'provide-aid':      "{0} extends aid to {1}, drawing the two closer",
        'appeal-for-support': "{0} appeals publicly to {1} for support against {2}",
        'answer-appeal':    "{0} sends aid and support to {1}",
        'forge-ties':       "{0} and {1} deepen their economic ties, becoming trading partners",
        'form-alliance':    "{0} and {1}, both menaced by {2}, seal a formal alliance",
        'defect-to':        "{0} abandons its alliance with {1} and aligns with {2} instead",
        'renounce-alliance': "{0} formally renounces its alliance with {1}",
        'skirmish':         "{0} and {1} clash along their border — a skirmish, short of open war",
        'covert-op':        "{0} strikes {1} from the shadows — sabotage below the threshold of war, never avowed",
        'expel-diplomats':  "{0} expels {1}'s diplomats, closing the channels between them",
        'arm-ally':         "{0} arms {1} against {2}, putting it on a war footing",
        'arm-partner':      "{0} arms its partner {1} against {2} — security assistance without a treaty",
        'protest':          "protests break out across {1}",
        'rise-up':          "the protests in {1} boil over into open uprising",
        'yield-to-pressure': "under pressure from the streets, {0} accepts a ceasefire with {1}",
        'crackdown':        "{0} cracks down on the protests",
        'crush-uprising':   "{0} crushes the uprising by force",
        'concede':          "{0} concedes to the protesters and enacts reforms",
        'promise-reforms':  "{0} promises reforms; the protests pause, but the grievance remains",
        'ease-repression':  "{0} eases its grip, lifting the repression",
        'backslide':        "{0} rolls back its reforms, and old grievances return",
        'government-falls': "the government of {0} falls; a new leadership promises reform",
        'demobilize':       "{0} stands down from its war footing",
        'recover':          "{0} turns to rebuilding at home",
        'lift-sanctions':   "{0} lifts its sanctions on {1}",
        'cut-aid':          "{0} cuts off its aid to {1}",
        'cut-ties':         "{0} winds down its economic ties with {1} — deliberate decoupling",
        'reward-reform':    "{0} lifts its sanctions on {1}, rewarding the reforms",
    }

    # a second telling of an action class already on stage: the plain
    # template repeated verbatim is the loudest tell of generated
    # prose ("X steps in to mediate..." twice in five beats), so a
    # repeat speaks in a variant voice that also marks the first
    # attempt as spent. Keyed like TEMPLATES; absent means the plain
    # template stands
    REPEAT_TEMPLATES = {
        'mediate':          "this time {0} steps in between {1} and {2}, reopening channels",
        'mediate-conflict': "this time {0} brokers the wartime talks between {1} and {2}",
        'consult':          "{0} and {1} talk again",
        'summit':           "{0} and {1} meet again at the summit table",
        'deescalate':       "{0} in turn steps back from confrontation with {1}",
        'negotiate':        "{0} and {1} in turn talk their dispute back down to normal relations",
        'skirmish':         "{0} and {1} clash again along their border",
        'covert-op':        "another covert blow lands in {1}, again bearing {0}'s fingerprints",
        'offensive':        "{0} keeps up its offensive against {1}",
        'strike':           "{0} launches a fresh wave of strikes against {1}",
        'impose-sanctions': "{0} imposes sanctions of its own on {1}",
        'targeted-sanctions': "{0} rolls out targeted sanctions of its own on {1}",
        'expel-diplomats':  "{0} in turn expels {1}'s diplomats",
        'mobilize':         "{0} in turn masses forces against {1}",
        'lift-sanctions':   "{0} in turn lifts its sanctions on {1}",
    }

    # why a beat happens, as a leading clause — the drivenBy ledger
    # (geopolitics.lp) spoken. Keyed by reason kind; {0}, {1} are the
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
        # the broker's follow-through leads the whole docket: a thaw
        # that rides a channel a mediator just reopened says so before
        # it cites pressure or geometry — otherwise the mediation
        # never gets its payoff in the prose ("answering Iran's
        # pressure" led the US climbdown while China's brokering went
        # unthanked). geopolitics.lp spends the credit when the
        # channel is later cut, so the clause never names a broker
        # whose door was slammed in the meantime
        'brokered-channel': "through the channel {0} reopened",
        'told-pressure':   "answering {0}'s pressure on the record",
        'under-sanctions': "with {0}'s sanctions biting",
        'gunpoint':        "with {0}'s forces massed",
        'standing-claim':  "with {0}'s demands standing on the record",
        'appeal-on-record': "with {0}'s appeal for help on the record",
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
        # the thread still outranks standing geometry: a beat that
        # rides the story's own fabric must say so before it reaches
        # for shared orbits or standing ties — after a settlement the
        # pressure clauses expire (geopolitics.lp), and the fallback
        # used to be "in China's shared orbit" for the United States
        'thread':          "on the strength of what the story has opened",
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
        'broker-stake':    "with interests of its own at stake in {1}",
        'broker-tie':      "trading on its standing tie to {1}",
        'broker-neighbor': "with the war on its doorstep",
        'broker-lifeline': "its own lifeline running through the conflict",
        'broker-crisis':   "stepping into the crisis on stage",
        'record-momentum': "the week's record already warming between them",
        # posited premises (abduction.lp): last in precedence — a
        # recorded reason always outranks an assumed one
        'quiet-understanding': "under their assumed understanding",
        'domestic-turn':   "true to its assumed new course",
        'hidden-grievance': "pressing its unstated quarrel",
        'domestic-hardening': "true to its assumed hardened course",
    }
    REASON_ORDER = list(REASON_PHRASES)

    # the stated premise, confessed before the telling (abduction.lp)
    ASSUMPTION_PHRASES = {
        'quiet-understanding':
            "a quiet understanding stands between {0} and {1}",
        'domestic-turn':
            "{0}'s government has quietly turned toward calm abroad",
        'hidden-grievance':
            "{0} nurses an unstated quarrel with {1}",
        'domestic-hardening':
            "{0}'s government has quietly hardened toward confrontation abroad",
    }

    # compact standings for the opening-state tables — the sharpest
    # first, so the eye meets war before it meets open channels
    SYMMETRIC_STANDING = {
        'in-conflict': 'at war',
        'hostile':     'openly hostile',
        'tense':       'tense',
        'allied':      'allies',
        'partners':    'trading partners',
        'talks':       'open channels',
    }
    DIRECTED_STANDING = {
        'sanctions': 'sanctions',
        'aid':       'providing aid',
        'occupies':  'occupation',
    }

    # full country names that take the definite article in prose
    ARTICLE_NAMES = {'United States', 'United Kingdom', 'Netherlands',
                     'Philippines'}

    # wire-copy metonyms: a country named twice in one sentence steps
    # down to its capital on the later mentions ("With the United
    # States' sanctions biting, Iran expels the United States's
    # diplomats" read the same name twice in one breath). Keyed by the
    # prettified name, article included
    METONYMS = {
        'the United States':  'Washington',
        'the United Kingdom': 'London',
        'China':              'Beijing',
        'Russia':             'Moscow',
        'Ukraine':            'Kyiv',
        'Iran':               'Tehran',
        'France':             'Paris',
        'Germany':            'Berlin',
        'India':              'New Delhi',
        'Japan':              'Tokyo',
        'Turkey':             'Ankara',
        'Poland':             'Warsaw',
        'Canada':             'Ottawa',
        'South Korea':        'Seoul',
        'North Korea':        'Pyongyang',
        'Egypt':              'Cairo',
        'Pakistan':           'Islamabad',
        'Taiwan':             'Taipei',
        'Belarus':            'Minsk',
    }

    def __init__(self, task, plan, model, horizon=None, cost=None):
        """The engine's digest (cost, charges, stated premise, the
        feature vector) comes from super(), which is also what unpacks
        `model` into self.shown; everything read here is geopolitics
        vocabulary — the roles, the drivenBy reasons, the relief truth
        marks."""
        super().__init__(task, plan, model, horizon=horizon, cost=cost)
        shown = self.shown

        # the roles: the protagonist, the opposition cast against it,
        # and the supporting cast beside it
        self.focal = next((s.arguments[0].string for s in shown
                           if s.match('focalCountry', 1)), None)
        self.antagonists = sorted(s.arguments[0].string for s in shown
                                  if s.match('antagonistCountry', 1))
        self.supporters = sorted(s.arguments[0].string for s in shown
                                 if s.match('supporterCountry', 1))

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

    # --- the topic's share of the ledger ----------------------------------

    def _ledger_extra(self):
        """The roles, which only this topic has."""
        return {'focal': self.focal,
                'antagonists': self.antagonists,
                'supporters': self.supporters}

    def _beat_extra(self, beat):
        """Each beat's spoken reasons, which only this topic has."""
        return {'drivenBy': [f'{k}({", ".join(a)})'
                             for k, *a in self.reasons.get(beat, [])]}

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

    # (_base, _sentence and _table are the engine's — inherited)

    def _polish(self, text):
        """One sentence's prose pass: later mentions of a country
        already named step down to its capital (never a population's
        possessor — "Iran's population" stays Iran's), and plural-form
        names take the bare possessive apostrophe (the United States'
        sanctions, not States's)."""
        for name, metonym in self.METONYMS.items():
            hits = [m.start() for m in re.finditer(
                r'(?<![A-Za-z])' + re.escape(name)
                + r"(?![a-z])(?!'s population)", text)]
            for pos in reversed(hits[1:]):
                text = text[:pos] + metonym + text[pos + len(name):]
        for name in self.ARTICLE_NAMES:
            if name.endswith('s'):
                text = text.replace(name + "'s", name + "'")
        return text

    # --- narration ----------------------------------------------------------

    def opening(self):
        """The opening state of the world — the board every telling of
        this window shares, so a ScenarioSet states it once."""
        lines = ['The world today:']
        sections = self._setting()
        for label, headers, rows in sections:
            lines.append(f'  {label}:')
            lines += self._table(headers, rows)
        if not sections:
            lines.append('  (a quiet world — no standing relations of note)')
        return '\n'.join(lines)

    def telling(self):
        """The story as text: its premise if it rests on one, one
        sentence per event, and — on focal runs — who it was about."""
        lines = []
        for kind, *args in self.assumptions:
            phrase = self.ASSUMPTION_PHRASES.get(kind)
            if phrase:
                lines.append('This scenario rests on one assumption: '
                             + phrase.format(*map(self.pretty, args))
                             + '.')
        lines.append('The story:')
        prev_reason = None
        told, spoken = set(), set()
        for beat, ai in enumerate(self.plan.actions, 1):
            params = [self.pretty(p) for p in ai.actual_parameters]
            base = self._base(ai.action.name)
            text = (self.TEMPLATES.get((base, len(params)))
                    or self.TEMPLATES.get(
                        base, base + ' (' + ', '.join(params) + ')'))
            if base == 'deescalate-relief' and beat not in self.mood_settled:
                text = ("{0} steps back from confrontation with {1} "
                        "and lifts its sanctions")
            # an action class already told once speaks in its repeat
            # voice, so the story never says the same sentence twice
            if base in told:
                text = (self.REPEAT_TEMPLATES.get((base, len(params)))
                        or self.REPEAT_TEMPLATES.get(base) or text)
            told.add(base)
            text = text.format(*params)
            # one clause per beat, each fresh while the docket lasts:
            # a clause already spoken yields to the beat's next-ranked
            # reason, and only when every reason is spent may the top
            # one return — never on two beats running
            reason = (None if base in self.EMBEDDED_REASON
                      else self._reason_clause(beat, spoken, prev_reason))
            if reason:
                text = f'{reason}, {text}'
                spoken.add(reason)
            prev_reason = reason
            lines.append(f'  {beat:>2}. ' + self._sentence(self._polish(text)))
        if self.focal:
            line = (f"The {self.span()}'s story centers on "
                    f'{self.pretty(self.focal)}.')
            if self.antagonists:
                line += (' Opposite it: '
                         + ', '.join(self.pretty(a)
                                     for a in self.antagonists) + '.')
            if self.supporters:
                line += (' Beside it: '
                         + ', '.join(self.pretty(a)
                                     for a in self.supporters) + '.')
            lines.append(line)
        return '\n'.join(lines)

    def _reason_clause(self, beat, spoken=frozenset(), prev=None):
        """The strongest drivenBy reason of a beat as a leading
        clause, or None — one clause, not the docket. A clause the
        story already `spoke` yields to the beat's next-ranked fresh
        reason; with the whole docket spent the top clause returns —
        but never the previous beat's (`prev`), which would read as a
        stutter."""
        clauses = []
        for kind, *args in self.reasons.get(beat, []):
            kind = kind.replace('_', '-')
            if kind not in self.REASON_PHRASES:
                continue
            clauses.append((self.REASON_ORDER.index(kind),
                            self.REASON_PHRASES[kind].format(
                                *map(self.pretty, args))))
        clauses.sort(key=lambda c: c[0])
        for _, clause in clauses:
            if clause not in spoken:
                return clause
        for _, clause in clauses:
            if clause != prev:
                return clause
        return None

    def _setting(self):
        """The dynamic opening state as non-empty table sections, each
        a (label, headers, rows) triple: relations BETWEEN countries and
        conditions WITHIN one. Static traits (adjacent, allied,
        dependent, ...) are scenario-invariant and stay out of the
        telling."""
        by_fluent, econ = defaultdict(list), {}
        for expr, val in self.task.explicit_initial_values.items():
            args = [str(a) for a in expr.args]
            if expr.fluent().name == 'economy':
                econ[args[0]] = int(str(val))
            elif val.is_true():
                by_fluent[expr.fluent().name].append(args)

        matrix = self._relation_matrix(by_fluent)

        within = []
        for args in by_fluent.get('mobilized', []):
            within.append((self.pretty(args[0]),
                           f'forces massed against {self.pretty(args[1])}'
                           if len(args) == 2 else 'on a war footing'))
        for args in by_fluent.get('discontent', []):
            within.append((self.pretty(args[1]), 'popular discontent'))
        for c, v in sorted(econ.items()):
            within.append((self.pretty(c),
                           f'{self._economy_band(v)} economy ({v})'))

        sections = []
        if matrix:
            sections.append(('Between countries (row → column)', *matrix))
        if within:
            sections.append(
                ('Within countries', ('Country', 'Condition'), within))
        return sections

    def _relation_matrix(self, by_fluent):
        """The between-country standings as a country×column matrix —
        each cell is the row country's standing toward the column,
        symmetric relations (at war, allies, ...) filling both sides of
        the diagonal, directed ones (sanctions, aid, occupation) the
        row→column side only. Returns (headers, rows), or None if no
        relation stands. The diagonal is a bare dot."""
        cells, countries, seen = defaultdict(list), set(), set()
        for mapping, symmetric in ((self.SYMMETRIC_STANDING, True),
                                   (self.DIRECTED_STANDING, False)):
            for name, standing in mapping.items():
                for a, b in by_fluent.get(name, []):
                    countries.update((a, b))
                    if not symmetric:
                        cells[(a, b)].append(standing)
                        continue
                    pair = tuple(sorted((a, b)))   # one entry per pair
                    if (name, pair) in seen:
                        continue
                    seen.add((name, pair))
                    cells[(a, b)].append(standing)
                    cells[(b, a)].append(standing)
        if not cells:
            return None
        order = sorted(countries)
        headers = ('',) + tuple(self.pretty(c) for c in order)
        rows = [(self.pretty(r),) + tuple(
                    '·' if r == c else ', '.join(cells.get((r, c), []))
                    for c in order)
                for r in order]
        return headers, rows

    @staticmethod
    def _economy_band(x):
        """A word for the economy index. The lower cuts are the gates
        the rules actually read: <=0 is the domain's `exhaustion` (what
        surrender, occupation and liberation need) and the engine's
        kick_when_down floor; <=1 is geopolitics.lp's `strain` driver,
        <=3 its `mutual_hurt`; and at >=4 BOTH sides are too comfortable
        for a ripe ceasefire, which is what the doctrine family's
        unripe_peace charges. The steady/strong split at 6 is cosmetic —
        no rule looks above 4."""
        return ('collapsed' if x <= 0 else 'reeling' if x <= 1 else
                'strained' if x <= 3 else 'steady' if x <= 6 else 'strong')
