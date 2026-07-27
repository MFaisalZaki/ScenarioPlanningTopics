"""The outbreak topic's voice: a solved model as a situation report.

A topic's voice is as elaborate as it wants to be. This one carries a
sentence per action class, a docket of reason clauses (the `drivenBy`
ledger `outbreak.lp` writes, spoken as the leading clause of a beat), and
two opening tables — where the pathogen stands in each country, and what
each country has to answer with.

The engine's half of the digest — the cost vector, the
`implausibility/4` charges, the stated premise, the ledger's shape — is
inherited from `polyscene.Scenario` and none of it is repeated here.
"""

from polyscene import Scenario


class OutbreakScenario(Scenario):

    # ------------------------------------------------------------------
    # one sentence per beat. {0} is the actor, {1} the counterpart, {2}
    # the third argument where a class has one
    # ------------------------------------------------------------------
    TEMPLATES = {
        # ---- the pathogen's register ---------------------------------
        'emerge':      "{0} emerges in {1}, out of the reservoir and into people",
        'seed':        "{0} reaches {1} from {2}, down a corridor nobody closed",
        'establish':   "transmission takes hold in {1}: the first clusters are its own",
        'resurge':     "{0} is back in {1}, through a door {1} had already closed",
        'surge':       "the clusters in {1} become sustained community transmission",
        'overwhelm_care':          "{1}'s hospitals begin to fill",
        'overwhelm_care_strained': "{1}'s health system is overwhelmed",
        'escape_immunity': "a variant of {0} slips past what {1}'s campaign bought",

        # ---- the pathogen's conciliatory register ---------------------
        'wane':   "the wave in {1} turns: transmission falls back to clusters",
        'recede': "the last clusters in {1} thin out to sporadic cases",

        # ---- the state against the pathogen --------------------------
        'screen_and_isolate':    "{0} finds the imported cases and isolates them",
        'suppress_transmission': "{0} breaks the chains of transmission, and the wave comes down",
        'vaccinate':             "{0} vaccinates against {1}",
        'contain_outbreak':      "{0} puts out the last clusters: the outbreak is contained",
        'certify_elimination':   "{0} is certified free of {1}",

        # ---- surveillance and the legal basis ------------------------
        'scale_testing':           "{0} stands up a testing policy",
        'trace_contacts':          "{0} starts tracing contacts",
        'stand_down_surveillance': "{0} stands the testing and tracing down",
        'declare_emergency':       "{0} declares a public-health emergency",
        'end_emergency':           "{0} lets the emergency lapse",
        'surge_hospitals':         "{0} surges beds, staff and oxygen into its hospitals",
        'rebuild_capacity':        "{0}'s health system gets back on its feet",

        # ---- [OxCGRT C1-C6] the standing measures --------------------
        'close_schools':      "{0} closes the schools",
        'reopen_schools':     "{0} reopens the schools",
        'close_workplaces':   "{0} closes workplaces",
        'reopen_workplaces':  "{0} lets workplaces open",
        'ban_gatherings':     "{0} bans public gatherings",
        'allow_gatherings':   "{0} lets people gather again",
        'order_stay_at_home': "{0} orders the population to stay at home",
        'lift_stay_at_home':  "{0} lifts the stay-at-home order",
        'mandate_masks':      "{0} mandates face coverings",
        'lift_masks':         "{0} drops the mask requirement",

        # ---- [OxCGRT C8] the border ----------------------------------
        'screen_arrivals':     "{0} starts screening arrivals from {1}",
        'quarantine_arrivals': "{0} quarantines arrivals from {1}",
        'seal_border':         "{0} seals its border against {1}",
        'ease_arrivals':       "{0} eases its border with {1} back to quarantine",
        'reopen_border':       "{0} reopens the corridor to {1}, arrivals screened",
        'resume_travel':       "{0} lets travel from {1} run normally again",
        'withhold_supplies':   "{0} stops the countermeasures {1} was counting on",
        'lift_embargo':        "{0} releases the supplies it was holding from {1}",
        'donate_countermeasures': "{0} sends {1} a consignment of countermeasures",
        'deploy_team':         "{0} puts field epidemiologists into {1}",

        # ---- [IHR] the coordinator -----------------------------------
        'notify_who':         "{0} notifies {1}",
        'request_assistance': "{0} asks {1} for help",
        'deploy_mission':     "{0} deploys a response team to {1}",
        'allocate_countermeasures': "{0} allocates {1} countermeasures from the common pool",
        'declare_pheic':      "{0} declares the outbreak in {1} a public health emergency of international concern",
        'issue_recommendations': "{0} issues temporary recommendations on {1}",
        'declare_over':       "{0} declares the emergency in {1} over",
        'close_mission':      "{0} closes out its mission in {1}",
    }

    # ------------------------------------------------------------------
    # why a beat happens, as a leading clause — the drivenBy ledger
    # outbreak.lp writes. ORDER IS THE RANKING: the narrator speaks the
    # highest-ranked clause the story has not used yet, so the strongest
    # reason leads and the prose stays prose.
    #
    # THE EPIDEMIOLOGY LEADS THE LOGISTICS, deliberately. The first cut
    # of this table ranked the official-sector help at the top, on
    # macrofin's reasoning that a backstop which opened the road and then
    # went unmentioned is the failure mode — and it produced "Kavenne's
    # consignment already landed, the last clusters in Serrana thin out",
    # crediting a delivery for a curve that Serrana's own testing and
    # tracing bent. A consignment is how a response is paid for; the
    # response is what makes the transmission fall, and in a topic whose
    # whole substance is why the curve bent, that is the clause the
    # sentence wants.
    # ------------------------------------------------------------------
    REASON_PHRASES = {
        'mission_deployed':     "With {0}'s team in country",
        'measures_in_force':    "The measures in force",
        'surveillance_in_force': "{0} finding its cases and tracing them",
        'distancing_in_force':  "Distancing and masks holding",
        'population_vaccinated': "{0} vaccinated",
        'susceptibles_depleted': "The wave running out of people to reach",
        'team_on_the_ground':   "With {0}'s epidemiologists on the ground",
        'asked_and_agreed':     "{0} having asked for it",
        'emergency_declared':   "The emergency of international concern declared",
        'supplies_delivered':   "{0}'s consignment already landed",
        'recommendations_issued': "On {0}'s recommendations",
        'prior_wave':           "On what the last wave left behind",
        'outbreak_contained':   "{0}'s outbreak contained",
        'elimination_certified': "{0} certified free of it",
        'transmission_ended':   "No cases left in {0}",
        'source_contained':     "{0}, where it came from, having put it out",
        'emergency_over':       "{0} having stood the emergency down",
        'own_border':           "Its own corridor to {1} still open",
        'outbreak_at_home':     "With the thing loose at home",
        'own_thread':           "On the thread the story has already opened",
        # the abduction menu's premises, spoken the same way
        'unreported_transmission': "The cases nobody counted in {0} being what they are",
        'undetected_importation':  "It having reached {0} unseen",
        'surveillance_gap':        "Nobody looking in {0}",
        'private_assurance':       "On {0}'s private assurance",
    }
    REASON_ORDER = list(REASON_PHRASES)

    #: how a principal reads in prose. The coordinator is an acronym, not
    #: a country, and should not be title-cased into one.
    METONYMS = {'who': 'WHO'}

    #: WHO's transmission classification, in words
    TRANSMISSION = {
        'clear':     'no cases',
        'imported':  'imported cases',
        'clusters':  'clusters of cases',
        'community': 'community transmission',
    }

    #: the health-system ladder, in words
    CAPACITY = {'capacity-ample': 'ample', 'capacity-strained': 'strained',
                'capacity-overwhelmed': 'overwhelmed'}

    #: standing marks worth stating on the board
    MARKS = {
        'reservoir':         'reservoir country',
        'emergency':         'emergency declared',
        'contained':         'outbreak contained',
        'eliminated':        'certified eliminated',
        'testing':           'testing policy',
        'tracing':           'contact tracing',
        'schools-closed':    'schools closed',
        'workplaces-closed': 'workplaces closed',
        'gatherings-banned': 'gatherings banned',
        'stay-at-home':      'stay-at-home order',
        'masks-required':    'masks required',
        'vaccinated':        'vaccinated',
    }

    #: standing relations worth stating on the board. `border-open` is
    #: deliberately absent: it is the default posture on every live
    #: corridor, so stating it would bury the corridors themselves.
    RELATIONS = {
        'linked':      'travel corridor with',
        'partners':    'health partnership with',
        'supplies':    'supplies countermeasures to',
        'embargo':     'withholding supplies from',
        'screening':   'screening arrivals from',
        'restricted':  'restricting arrivals from',
        'sealed':      'border sealed against',
        'mission':     'team deployed in',
        'pheic':       'emergency declared over',
        'notified':    'notified of the outbreak in',
    }

    #: relations that hold both ways on the board and should be stated
    #: once
    SYMMETRIC = ('linked', 'partners')

    def __init__(self, task, plan, model, horizon=None, cost=None):
        """The engine's digest (cost, charges, stated premise, the
        feature vector) comes from super(); everything read here is
        outbreak vocabulary — the roles and the drivenBy reasons."""
        super().__init__(task, plan, model, horizon=horizon, cost=cost)
        shown = self.shown

        self.focal = next((s.arguments[0].string for s in shown
                           if s.match('focalCountry', 1)), None)
        self.antagonists = sorted(s.arguments[0].string for s in shown
                                  if s.match('antagonistParty', 1))
        self.supporters = sorted(s.arguments[0].string for s in shown
                                 if s.match('supportParty', 1))

        # the drivenBy ledger: beat -> [(kind, *args), ...]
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

    # --- the topic's share of the ledger ----------------------------------

    def _ledger_extra(self):
        return {'focal': self.focal,
                'antagonists': self.antagonists,
                'supporters': self.supporters}

    def _beat_extra(self, beat):
        return {'drivenBy': [f'{k}({", ".join(a)})'
                             for k, *a in self.reasons.get(beat, [])]}

    # --- wording helpers --------------------------------------------------

    def pretty(self, name):
        """serrana -> Serrana; who -> WHO; disease-x -> Disease X."""
        name = str(name)
        return self.METONYMS.get(name,
                                 ' '.join(w.capitalize() for w in name.split('-')))

    def span(self):
        """What the window reads as in prose. A beat is a WEEK here: the
        policy record (OxCGRT) is daily and the case series is daily, but
        the things this topic tells — a classification changing, a
        measure taking effect, a wave turning — move on weeks. The acute
        days of a hospital being overrun are compressed into one beat,
        which is a real limit of the time base and not a choice the
        narration can undo."""
        h = self.horizon or 0
        return ('week' if h <= 1 else 'month' if h <= 5 else
                'quarter' if h <= 13 else 'year')

    # --- the opening board -------------------------------------------------

    def opening(self):
        """The board every telling of this run opens on: where the
        pathogen stands in each country, and what each has to answer
        with."""
        init = self.task.explicit_initial_values
        truths, numbers = [], {}
        for expr, val in init.items():
            name, args = expr.fluent().name, [str(a) for a in expr.args]
            if val.is_true():
                truths.append((name, args))
            elif not val.is_constant() or str(val) in ('true', 'false'):
                continue
            else:
                numbers[(name, tuple(args))] = str(val)

        held = lambda n: [a for f, a in truths if f == n]

        # --- where the pathogen stands ----------------------------------
        # the epidemic ladder is dyadic (pathogen, country), so the
        # country is the SECOND argument
        stance, pathogens = {}, set()
        for fluent, label in self.TRANSMISSION.items():
            for args in held(fluent):
                stance[args[1]] = label
                pathogens.add(args[0])

        capacity = {}
        for fluent, label in self.CAPACITY.items():
            for args in held(fluent):
                capacity[args[0]] = label

        marks = {}
        for fluent, label in self.MARKS.items():
            for args in held(fluent):
                marks.setdefault(args[0], []).append(label)

        rows = []
        for c in sorted(capacity):
            pile = numbers.get(('stockpile', (c,)), '·')
            rows.append((self.pretty(c), stance.get(c, '·'), capacity[c], pile,
                         '; '.join(sorted(marks.get(c, []))) or '·'))

        agent = ' and '.join(sorted(map(self.pretty, pathogens))) or 'the pathogen'
        lines = [f'The board today — {agent}:', '  Each country:']
        lines += self._table(('Country', 'Transmission', 'Health system',
                              'Stockpile', 'Standing'), rows, indent='  ')

        # --- who is tied to whom ----------------------------------------
        ties = []
        for fluent, label in self.RELATIONS.items():
            for args in held(fluent):
                if len(args) != 2 or args[0] == args[1]:
                    continue
                # symmetric relations are held both ways; state once
                if fluent in self.SYMMETRIC and args[0] > args[1]:
                    continue
                ties.append((self.pretty(args[0]), label, self.pretty(args[1])))
        if ties:
            lines.append('  Between them:')
            lines += self._table(('', 'Relation', ''), sorted(set(ties)),
                                 indent='  ')
        return '\n'.join(lines)

    # --- the telling -------------------------------------------------------

    def telling(self):
        """The window, one sentence per beat, each led by its strongest
        fresh reason."""
        lines = []
        for kind, *args in self.assumptions:
            lines.append('This scenario rests on one assumption: '
                         + kind.replace('-', ' ') + ' in '
                         + ' and '.join(map(self.pretty, args)) + '.')

        lines.append('The story:')
        spoken, prev = set(), None
        for beat, ai in enumerate(self.plan.actions, 1):
            params = [self.pretty(p) for p in ai.actual_parameters]
            base = self._base(ai.action.name).replace('-', '_')
            text = (self.TEMPLATES.get(base)
                    or base + ' (' + ', '.join(params) + ')').format(*params)
            clause = self._reason_clause(beat, spoken, prev)
            if clause:
                spoken.add(clause)
                prev = clause
                text = clause + ', ' + text
            lines.append(f'  {beat:>2}. ' + self._sentence(text))

        if self.focal:
            line = f"The {self.span()}'s story is {self.pretty(self.focal)}'s."
            if self.antagonists:
                line += (' Against it: '
                         + ', '.join(map(self.pretty, self.antagonists)) + '.')
            if self.supporters:
                line += (' Beside it: '
                         + ', '.join(map(self.pretty, self.supporters)) + '.')
            lines.append(line)
        return '\n'.join(lines)

    def _reason_clause(self, beat, spoken=frozenset(), prev=None):
        """The strongest drivenBy reason of a beat as a leading clause,
        or None — one clause, not the docket. A clause the story already
        `spoke` yields to the beat's next-ranked fresh reason; with the
        docket spent the top clause returns, but never the previous
        beat's, which would read as a stutter."""
        clauses = []
        for kind, *args in self.reasons.get(beat, []):
            kind = kind.replace('_', '-').replace('-', '_')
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
