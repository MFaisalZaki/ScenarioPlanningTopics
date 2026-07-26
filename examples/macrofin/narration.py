"""The macro-financial topic's voice: a solved model as a stability report.

A topic's voice is as elaborate as it wants to be. This one carries a
sentence per action class, a docket of reason clauses (the `drivenBy`
ledger `macrofin.lp` writes, spoken as the leading clause of a beat), and
two opening tables — what the market thinks of each economy, and what
shape each economy is in.

The engine's half of the digest — the cost vector, the
`implausibility/4` charges, the stated premise, the ledger's shape — is
inherited from `polyscene.Scenario` and none of it is repeated here.
"""

from polyscene import Scenario


class MacrofinScenario(Scenario):

    # ------------------------------------------------------------------
    # one sentence per beat. {0} is the actor, {1} the counterpart, {2}
    # the third argument where a class has one
    # ------------------------------------------------------------------
    TEMPLATES = {
        # ---- the market's coercive register --------------------------
        'reprice':        "{0} reprices {1}'s debt, and the credit boom turns to strain",
        'reprice_calm':   "{0} reprices {1}'s debt: funding costs step up",
        'reprice_peer':   "{0} marks {1} down on {2}'s account — the exposure is on its banks' books",
        'sudden_stop':    "{1} loses market access outright: a sudden stop",
        'attack_peg':     "{0} tests {1}'s peg to {2}, and reserves go out the door",
        'run_on_banks':   "depositors run on {1}'s banks, and the strain becomes a crisis",
        'cut_off':        "{0} writes {1} off — the debt is in default",

        # ---- the market's conciliatory register -----------------------
        'resume_lending': "{0} lends to {1} freely again",
        'restore_access': "{1} gets back to market, on sufferance",

        # ---- the sovereign against its creditors ----------------------
        'impose_controls':        "{0} closes the capital account",
        'lift_controls':          "{0} reopens the capital account",
        'honour_debt':            "{0} pays the maturity through, out of reserves it can barely spare",
        'restructure_debt':       "{0} restructures the debt it has already stopped paying",
        'restructure_preemptive': "{0} restructures pre-emptively, ahead of the default it can see coming",
        'default_on_debt':        "{0} stops paying: a sovereign default",

        # ---- [iMaPP] macroprudential policy ---------------------------
        'tighten_borrower':  "{0} tightens loan-to-value and debt-service limits, and the credit boom cools",
        'tighten_capital':   "{0} raises the countercyclical capital buffer",
        'tighten_liquidity': "{0} tightens liquidity and reserve requirements",
        'tighten_fx':        "{0} caps the banks' open foreign-currency positions",
        'release_capital':   "{0} releases the countercyclical buffer",
        'loosen_borrower':   "{0} relaxes borrower limits, and credit runs again",

        # ---- [CB] monetary and FX policy ------------------------------
        'hike_rate':         "{0} raises the policy rate and holds it there",
        'cut_rate':          "{0} cuts the policy rate",
        'intervene_fx':      "{0} spends reserves defending its peg to {1}",
        'devalue':           "{0} lets the peg to {1} go",
        'provide_liquidity': "{0}'s central bank lends to its banks against collateral",

        # ---- [LV] the crisis-response taxonomy ------------------------
        'guarantee_deposits':       "{0} guarantees the deposits of the whole banking system",
        'guarantee_deposits_tight': "{0} guarantees the whole banking system's deposits — against a balance sheet already stretched",
        'freeze_deposits':          "{0} freezes deposits and shuts the banks",
        'unfreeze_deposits':        "{0} reopens the banks",
        'recapitalize':             "{0} recapitalizes the banks out of public funds",
        'recapitalize_tight':       "{0} recapitalizes the banks with what fiscal room is left",
        'nationalize':              "{0} takes the banks into public ownership",
        'resolve_crisis':           "{0}'s banking crisis closes: the system is solvent and the run has stopped",

        # ---- third parties and the program ----------------------------
        'open_swap_line':       "{0} opens a swap line to {1}",
        'close_swap_line':      "{0} closes its swap line to {1}",
        'extend_bilateral':     "{0} extends {1} a bilateral credit line",
        'request_program':      "{0} goes to {1}",
        'grant_program':        "{0} agrees a program with {1}, conditions attached",
        'comply_conditionality': "{0} delivers the adjustment {1} asked for",
        'exit_program':         "{0} closes out its programme with {1}",
    }

    # ------------------------------------------------------------------
    # why a beat happens, as a leading clause — the drivenBy ledger
    # macrofin.lp writes. ORDER IS THE RANKING: the narrator speaks the
    # highest-ranked clause the story has not used yet, so the strongest
    # reason leads and the prose stays prose. The official-sector
    # backstops come first deliberately: a swap line or a program that
    # opened the road and then went unmentioned is the failure mode.
    # ------------------------------------------------------------------
    REASON_PHRASES = {
        'backstopped':        "With {0}'s swap line behind it",
        'program_complied':   "The adjustment delivered",
        'asked_on_terms':     "{0} having asked, and the terms agreed",
        'program_in_force':   "With {0}'s programme in force",
        'peer_support':       "With {0}'s line already drawn",
        'own_book':           "Its own banks on the hook in {1}",
        'overhang_cleared':   "The debt overhang cleared",
        'banks_recapitalized': "{0}'s banks recapitalized",
        'crisis_resolved':    "With {0}'s banking crisis closed",
        'guarantee_standing': "The deposit guarantee holding",
        'paid_through':       "{0} having paid through the squeeze",
        'peg_abandoned':      "The peg gone, and with it the thing under attack",
        'tightened':          "With {0}'s policy rate raised and held",
        'macropru_tightened': "{0}'s macroprudential stance tightened",
        'buffers_rebuilt':    "{0}'s buffers rebuilt",
        'peer_resolved':      "{0}'s own crisis resolved",
        'global_easing':      "{0} having eased, and global funding conditions with it",
        'under_pressure':     "With the squeeze on",
        'own_thread':         "On the thread the story has already opened",
        # the abduction menu's premises, spoken the same way
        'private_assurance':  "On {0}'s private assurance",
        'supervisory_forbearance': "The supervisor looking the other way",
        'hidden_losses':      "The hole in {0}'s books being what it is",
        'deposit_flight':     "With money quietly leaving {0} already",
    }
    REASON_ORDER = list(REASON_PHRASES)

    #: how a principal reads in prose. The market and the Fund are not
    #: countries and should not read like them.
    METONYMS = {'creditors': 'the market', 'imf': 'the Fund'}

    #: the domestic condition ladder, in words
    CONDITION = {
        'calm':      'steady',
        'boom':      'credit boom',
        'strained':  'under strain',
        'in-crisis': 'banking crisis',
        'resolved':  'crisis resolved',
    }

    #: the market's stance, in words
    CONFIDENCE = {
        'funding-open': 'funded freely',
        'wary':         'wary — spreads out',
        'shut-out':     'shut out of the market',
        'in-default':   'in default',
    }

    #: the fiscal-space ladder, in words
    SPACE = {'space-ample': 'ample', 'space-tight': 'tight',
             'space-exhausted': 'exhausted'}

    #: standing marks worth stating on the board
    MARKS = {
        'anchor':        'issues the reserve currency',
        'fx-debt':       'borrows in foreign currency',
        'open-account':  'open capital account',
        'controls':      'capital controls in force',
        'guaranteed':    'deposits guaranteed',
        'frozen':        'deposits frozen',
        'restructured':  'debt restructured',
        'devalued':      'currency devalued',
        'nationalized':  'banks in public hands',
        'recapitalized': 'banks recapitalized',
    }

    #: standing relations worth stating on the board
    RELATIONS = {'exposed': 'holds claims on', 'partners': 'partnered with',
                 'swap-line': 'swap line with', 'pegged': 'pegged to',
                 'program': 'program with'}

    def __init__(self, task, plan, model, horizon=None, cost=None):
        """The engine's digest (cost, charges, stated premise, the
        feature vector) comes from super(); everything read here is
        macro-financial vocabulary — the roles and the drivenBy reasons."""
        super().__init__(task, plan, model, horizon=horizon, cost=cost)
        shown = self.shown

        self.focal = next((s.arguments[0].string for s in shown
                           if s.match('focalEconomy', 1)), None)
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
        """borvia -> Borvia; creditors -> the market."""
        name = str(name)
        return self.METONYMS.get(name,
                                 ' '.join(w.capitalize() for w in name.split('-')))

    def span(self):
        """What the window reads as in prose. A beat is a MONTH here,
        not a week: iMaPP records macroprudential actions monthly, BIS
        credit gaps are quarterly, and Laeven-Valencia dates crises to
        the year. The acute phase of a run — a weekend — is compressed
        into one beat, which is a real limit of the time base and not a
        choice the narration can undo."""
        h = self.horizon or 0
        return ('month' if h <= 1 else 'quarter' if h <= 3 else
                'year' if h <= 12 else 'cycle')

    # --- the opening board -------------------------------------------------

    def opening(self):
        """The board every telling of this run opens on: what the market
        thinks of each economy, and what shape each economy is in."""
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

        # --- what the market thinks -------------------------------------
        stance = {}
        for fluent, label in self.CONFIDENCE.items():
            for args in held(fluent):
                stance[args[1]] = label

        # --- what shape each economy is in ------------------------------
        condition, space = {}, {}
        for fluent, label in self.CONDITION.items():
            for args in held(fluent):
                condition[args[0]] = label
        for fluent, label in self.SPACE.items():
            for args in held(fluent):
                space[args[0]] = label

        marks = {}
        for fluent, label in self.MARKS.items():
            for args in held(fluent):
                marks.setdefault(args[0], []).append(label)

        rows = []
        for c in sorted(condition):
            buf = numbers.get(('buffer', (c,)), '·')
            rows.append((self.pretty(c), stance.get(c, '·'), condition[c],
                         buf, space.get(c, '·'),
                         '; '.join(sorted(marks.get(c, []))) or '·'))

        lines = ['The board today:', '  Each economy:']
        lines += self._table(('Economy', 'Market access', 'Condition',
                              'Buffer', 'Fiscal space', 'Standing'), rows,
                             indent='  ')

        # --- who is tied to whom ----------------------------------------
        ties = []
        for fluent, label in self.RELATIONS.items():
            for args in held(fluent):
                if len(args) != 2 or args[0] == args[1]:
                    continue
                # partnerships are held both ways on the board; state once
                if fluent == 'partners' and args[0] > args[1]:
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
                         + kind.replace('-', ' ') + ' at '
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
