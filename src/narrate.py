"""Render generated scenarios as analyst-readable prose briefs.

Deterministic template rendering, no LLM in the loop: a headline derived
from the stratum and the decisive events, a setting paragraph derived from
the problem's initial state, one sentence per event (annotated with economy
movements, read off the simulated states), and a closing paragraph locating
the world at horizon end. Everything is computed from the task and the
simulation, not from string-matching the action list, so it keeps working
when the problem file changes (e.g. GDELT-grounded countries).

Kept separate from generation so a later LLM pass can rewrite the wording
without touching the pipeline; the JSON keeps the raw action strings for
traceability. A Narrator is built once per parsed task; all the wording —
event templates, relation phrasings, name prettification — lives in class
attributes and classmethods, so a restyled narrator can subclass and
override them without touching the rendering logic.
"""

from itertools import combinations


class Narrator:
    """Prose renderer for one problem: setting(), brief(), and the pieces
    brief() is made of (event(), headline(), landing()). Holds the task and
    its cast so the per-scenario methods only take what varies — plans and
    simulated states."""

    # security ladder levels, most severe first; text for the landing
    # paragraph (the economic partners tie is reported separately)
    LEVELS = ['in-conflict', 'hostile', 'tense', 'neutral']
    LEVEL_TEXT = {
        'in-conflict': '{a} and {b} are at war',
        'hostile':     '{a} and {b} are locked in a hostile standoff',
        'tense':       'relations between {a} and {b} are tense',
    }

    # one sentence per event; {0}, {1}, ... are prettified action parameters
    TEMPLATES = {
        'demand':           "{0} presses demands on {1}, souring relations",
        'divert':           "facing unrest at home, {0}'s leadership manufactures a dispute with {1} to rally the public",
        'condemn':          "{0} publicly condemns the repression in {1}, and relations sour",
        'threaten':         "{0} issues open threats against {1} — relations turn hostile and channels close",
        'impose-sanctions': "{0} imposes sanctions on {1}, biting into its economy and stoking popular discontent",
        'sanction-dependent': "{0} cuts off {1}, weaponizing a trade tie {1} cannot afford to lose — the cutoff bites twice as deep on the dependent side",
        'sanction-supplier': "{0} sanctions {1}, its own economic lifeline, paying a premium to cut a tie it depends on",
        'mobilize':         "{0} mobilizes, citing its standoff with {1}",
        'back-ally':        "{0} comes to the defense of its ally {2}, turning openly hostile toward {1}",
        'join-war':         "{0} enters the war at {2}'s side, opening a new front against {1}",
        'attack':           "{0}'s forces cross the border into {1}: open war",
        'strike':           "{0} launches long-range strikes against {1}: open war",
        'offensive':        "{0} presses a sustained offensive against {1}, grinding both war chests and deepening war-weariness",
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
        # v8 de-escalation package
        'demobilize':       "{0} stands down from its war footing",
        'recover':          "{0} turns to rebuilding at home",
        'lift-sanctions':   "{0} lifts its sanctions on {1}",
    }

    # events whose economy movements are worth annotating in-line
    ECON_EVENTS = {'impose-sanctions', 'sanction-dependent',
                   'sanction-supplier', 'mobilize', 'attack', 'strike',
                   'join-war', 'offensive', 'provide-aid', 'recover'}

    # gerund phrasings for leading-indicator watch lines ("Watch for: …");
    # {0}, {1}, ... are prettified action parameters, as in TEMPLATES
    WATCH_TEMPLATES = {
        'demand':           "{0} pressing demands on {1}",
        'divert':           "{0} manufacturing a dispute with {1}",
        'condemn':          "{0} publicly condemning repression in {1}",
        'threaten':         "{0} openly threatening {1}",
        'impose-sanctions': "a fresh {0} sanctions package against {1}",
        'sanction-dependent': "{0} cutting dependent {1} off from their trade",
        'sanction-supplier': "{0} sanctioning its own supplier {1}",
        'mobilize':         "{0} mobilizing",
        'back-ally':        "{0} coming to {2}'s defense against {1}",
        'join-war':         "{0} entering the war against {1}",
        'attack':           "{0} invading {1}",
        'strike':           "{0} striking {1}",
        'offensive':        "a sustained {0} offensive against {1}",
        'consult':          "{0} and {1} opening direct talks",
        'mediate':          "{0} brokering talks between {1} and {2}",
        'mediate-conflict': "{0} brokering wartime talks between {1} and {2}",
        'ceasefire':        "a ceasefire between {0} and {1}",
        'deescalate':       "{0} stepping back from confrontation with {1}",
        'negotiate':        "{0} and {1} settling their dispute",
        'provide-aid':      "{0} extending aid to {1}",
        'forge-ties':       "{0} and {1} deepening economic ties",
        'protest':          "protests breaking out across {1}",
        'crackdown':        "{0} cracking down on protests",
        'concede':          "{0} conceding to protesters",
        # v8 de-escalation package
        'demobilize':       "{0} demobilizing",
        'recover':          "{0} turning to economic rebuilding",
        'lift-sanctions':   "{0} lifting its sanctions on {1}",
    }

    # full country names that take the definite article in prose
    ARTICLE_NAMES = {'United States', 'United Kingdom', 'Netherlands',
                     'Philippines'}

    def __init__(self, task):
        self.task = task
        self.countries = [o for o in task.all_objects
                          if o.type.name == 'country']
        self.has_economy = any(f.name == 'economy' for f in task.fluents)

    # --- wording helpers ----------------------------------------------------

    @classmethod
    def pretty(cls, name):
        """alden -> Alden, united-states -> the United States, mda -> MDA,
        borvia-pop -> Borvia's population."""
        name = str(name)
        if name.endswith('-pop'):
            return cls.pretty(name[:-4]) + "'s population"
        if len(name) == 3 and '-' not in name:
            return name.upper()   # a code the naming table doesn't cover
        full = ' '.join(w.capitalize() for w in name.split('-'))
        return 'the ' + full if full in cls.ARTICLE_NAMES else full

    @staticmethod
    def _sentence(text):
        text = text[0].upper() + text[1:] + '.'
        # AP-style possessive for names ending in s: "the United States' forces"
        return text.replace("s's ", "s' ")

    # --- state probes -------------------------------------------------------

    def _true(self, state, fluent, *objs):
        return state.get_value(self.task.fluent(fluent)(*objs)).is_true()

    def _econ(self, state, country):
        value = state.get_value(
            self.task.fluent('economy')(country)).constant_value()
        return str(int(value)) if value == int(value) else str(value)

    def _level(self, state, a, b):
        """The dyad's relation level (symmetric by invariant, one probe
        each)."""
        for level in self.LEVELS[:-1]:
            if self._true(state, level, a, b) or self._true(state, level, b, a):
                return level
        return 'neutral'

    def _populations(self, init):
        """country -> its population group (problem convention: one each)."""
        groups = [o for o in self.task.all_objects if o.type.name == 'group']
        return {c: g for c in self.countries for g in groups
                if self._true(init, 'population-of', g, c)}

    # --- rendering ----------------------------------------------------------

    def setting(self, init):
        """One line per country: traits, economy, geography, alliances,
        unrest."""
        pops = self._populations(init)
        lines = []
        for c in self.countries:
            traits = []
            traits.append('revisionist' if self._true(init, 'revisionist', c)
                          else 'status-quo')
            if self._true(init, 'major-power', c):
                traits.append('major power')
            bits = [' '.join(traits)]
            if self.has_economy:
                bits.append(f'economy {self._econ(init, c)}')
            neighbours = [d for d in self.countries if d != c
                          and self._true(init, 'adjacent', c, d)]
            if neighbours:
                bits.append('borders ' + ' and '.join(self.pretty(d.name) for d in neighbours))
            allies = [d for d in self.countries if d != c
                      and self._true(init, 'allied', c, d)]
            if allies:
                bits.append('allied with ' + ' and '.join(self.pretty(d.name) for d in allies))
            if c in pops and self._true(init, 'discontent', pops[c], c):
                bits.append('its population is restive')
            lines.append(f'{self.pretty(c.name)} — ' + '; '.join(bits) + '.')
        # relations that do not start neutral, standing trade ties,
        # standing sanctions regimes (grouped by target), and war footings
        standing = []
        for a, b in combinations(self.countries, 2):
            level = self._level(init, a, b)
            if level != 'neutral':
                text = self.LEVEL_TEXT[level].format(a=self.pretty(a.name), b=self.pretty(b.name))
                if self._true(init, 'talks', a, b):
                    text += ', with channels open'
                standing.append(text)
        for a, b in combinations(self.countries, 2):
            if not self._true(init, 'partners', a, b):
                continue
            pair = f'{self.pretty(a.name)} and {self.pretty(b.name)}'
            standing.append(pair + (' remain trading partners despite the tension'
                                    if self._level(init, a, b) != 'neutral'
                                    else ' are trading partners'))
        for tgt in self.countries:
            srcs = [s for s in self.countries if s != tgt
                    and self._true(init, 'sanctions', s, tgt)]
            if srcs:
                standing.append(f'{self.pretty(tgt.name)} is under sanctions from '
                                + ' and '.join(self.pretty(s.name) for s in srcs))
        armed = [c for c in self.countries if self._true(init, 'mobilized', c)]
        if armed:
            standing.append(' and '.join(self.pretty(c.name) for c in armed)
                            + (' are' if len(armed) > 1 else ' is') + ' mobilized')
        if standing:
            lines.append('As the horizon opens: ' + '; '.join(standing) + '.')
        # lines may open with an article name ("the United States — ...")
        return ' '.join(l[0].upper() + l[1:] for l in lines)

    def event(self, action_instance, before, after):
        name = action_instance.action.name
        args = list(action_instance.actual_parameters)
        params = [str(p) for p in args]
        text = self.TEMPLATES.get(name, name + '(' + ', '.join(params) + ')')
        text = text.format(*[self.pretty(p) for p in params])
        # state-aware touches, read off the simulation
        if name == 'deescalate' and self._true(before, 'sanctions', args[0], args[1]):
            text += ', lifting its sanctions'
        if name == 'protest' and (self._true(before, 'repressed', args[0], args[1])
                                  or self._true(before, 'reformed', args[1])):
            text = f'fresh protests erupt across {self.pretty(params[1])}'
        if name == 'provide-aid' and self._true(before, 'partners', args[0], args[1]):
            text = (f'{self.pretty(params[0])} sends a fresh aid package to '
                    f'{self.pretty(params[1])}, replenishing its war chest')
        if name == 'impose-sanctions' and self._true(before, 'sanctions', args[1], args[0]):
            text = (f"{self.pretty(params[0])} answers {self.pretty(params[1])}'s "
                    f"sanctions with counter-sanctions of its own")
        if (name in ('impose-sanctions', 'attack', 'strike', 'join-war')
                and self._true(before, 'partners', args[0], args[1])):
            text += ', severing their trade ties'
        if name in self.ECON_EVENTS and self.has_economy:
            moved = [c for c in self.countries
                     if self._econ(before, c) != self._econ(after, c)]
            if moved:
                text += ' (economy: ' + ', '.join(
                    f'{self.pretty(c.name)} now {self._econ(after, c)}' for c in moved) + ')'
        return self._sentence(text)

    def watch_line(self, action_instance, indicator):
        """The leading-indicator sentence for a brief: what to watch in the
        news feed, with the CAMEO root and actors that make it a runnable
        query, and how much of the portfolio the event rules out."""
        if indicator['rules_out'] == 0:
            return ("No single early event separates this future from the "
                    "rest of the set — it is distinguished only by where "
                    "it lands.")
        params = [str(p) for p in action_instance.actual_parameters]
        phrase = self.WATCH_TEMPLATES.get(action_instance.action.name,
                                          str(action_instance))
        phrase = phrase.format(*[self.pretty(p) for p in params])
        actors = [self.pretty(a) for a in indicator['actors']]
        where = ('–' if indicator['mutual'] else '→').join(actors)
        tail = ("seen in no other future in this set"
                if indicator['rules_out'] == indicator['of'] else
                f"rules out {indicator['rules_out']} of {indicator['of']} "
                "alternative futures")
        text = (f"{phrase} (CAMEO {indicator['cameo_root']}, {where}; "
                f"event {indicator['step']} of this future) — {tail}")
        return self._sentence(text)

    def headline(self, plan, init, final, stratum):
        dyad = lambda a, b: f'{self.pretty(a.name)}–{self.pretty(b.name)}'
        pairs = lambda level: [(a, b) for a, b in combinations(self.countries, 2)
                               if self._level(final, a, b) == level]
        wars = [(str(ai.action.name), [str(p) for p in ai.actual_parameters])
                for ai in plan.actions if ai.action.name in ('attack', 'strike')]
        war_pairs = pairs('in-conflict')
        # war events whose dyad is still at war at horizon end; an inherited
        # standing war must not put a settled flare-up in the headline
        live = [w for w in wars
                if any({w[1][0], w[1][1]} == {a.name, b.name} for a, b in war_pairs)]

        if live:
            verb = {'attack': 'invades', 'strike': 'strikes'}[live[-1][0]]
            return f'War: {self.pretty(live[-1][1][0])} {verb} {self.pretty(live[-1][1][1])}'
        if wars:
            return 'A war flares and burns out'
        if war_pairs:
            label = 'The war endures' if stratum == 'frozen' else 'War'
            return f'{label}: ' + ', '.join(dyad(a, b) for a, b in war_pairs)
        if pairs('hostile'):
            armed = any(self._true(final, 'mobilized', c) for c in self.countries)
            label = 'Armed standoff' if armed else 'Standoff'
            return f'{label}: ' + ', '.join(dyad(a, b) for a, b in pairs('hostile'))
        if pairs('tense'):
            return 'Contained frictions: ' + ', '.join(dyad(a, b) for a, b in pairs('tense'))
        forged = [(a, b) for a, b in combinations(self.countries, 2)
                  if self._true(final, 'partners', a, b)
                  and not self._true(init, 'partners', a, b)]
        if forged:
            return 'Quiet consolidation: ' + ', '.join(dyad(a, b) for a, b in forged)
        return 'An uneventful horizon'

    def landing(self, init, final):
        pops = self._populations(init)
        parts = []
        for a, b in combinations(self.countries, 2):
            level = self._level(final, a, b)
            if level == 'neutral':
                if self._level(init, a, b) != 'neutral':
                    parts.append(f'{self.pretty(a.name)} and {self.pretty(b.name)} are back to normal relations')
                continue
            text = self.LEVEL_TEXT[level].format(a=self.pretty(a.name), b=self.pretty(b.name))
            if level in ('tense', 'hostile', 'in-conflict') and self._true(final, 'talks', a, b):
                text += ', with channels open'
            parts.append(text)
        for a, b in combinations(self.countries, 2):
            pair = f'{self.pretty(a.name)} and {self.pretty(b.name)}'
            was = self._true(init, 'partners', a, b)
            now = self._true(final, 'partners', a, b)
            if was and not now:
                parts.append(f'the trade ties between {pair} lie severed')
            elif now and not was:
                parts.append(f'{pair} have become trading partners')
        for a in self.countries:
            for b in self.countries:
                if a != b and self._true(final, 'sanctions', a, b):
                    parts.append(f"{self.pretty(a.name)}'s sanctions on {self.pretty(b.name)} are in force")
        armed = [c for c in self.countries if self._true(final, 'mobilized', c)]
        if armed:
            parts.append(' and '.join(self.pretty(c.name) for c in armed)
                         + (' remain mobilized' if len(armed) > 1 else ' remains mobilized'))
        for c, p in pops.items():
            if self._true(final, 'reformed', c):
                parts.append(f'{self.pretty(c.name)} has enacted reforms at home')
            if self._true(final, 'repressed', p, c):
                parts.append(f"{self.pretty(c.name)}'s population lives under repression")
            if self._true(final, 'protesting', p, c):
                parts.append(f'protests continue in {self.pretty(c.name)}')
        landing = self._sentence('; '.join(parts)) if parts else 'The map is unchanged.'
        if self.has_economy:
            landing += ' War chests: ' + ', '.join(
                f'{self.pretty(c.name)} {self._econ(init, c)} → {self._econ(final, c)}'
                for c in self.countries) + '.'
        return landing

    def brief(self, plan, states, stratum):
        """(headline, narrative, landing) for one simulated scenario."""
        narrative = ' '.join(self.event(ai, states[t], states[t + 1])
                             for t, ai in enumerate(plan.actions))
        headline = self.headline(plan, states[0], states[-1], stratum)
        landing = self.landing(states[0], states[-1])
        return headline, narrative, landing
