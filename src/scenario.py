"""Generated futures, wrapped: Scenario is one future (plan, trajectory,
and analyst-ready prose); Portfolio is the collection plus everything the
futures share — the board, the numbering, the leading indicators (a
portfolio-relative property), and the output documents."""
import json

from unified_planning.model.fluent import get_all_fluent_exp
from unified_planning.shortcuts    import SequentialSimulator

import tempo
from narrate import Narrator


# --- leading indicators ---------------------------------------------------------
#
# A future's leading indicator is the earliest event that tells an analyst
# THIS future is unfolding rather than any sibling in the portfolio.
# Uniqueness is computed on what the news feed can distinguish, not on
# internal action names: attack/strike/join-war between the same pair all
# read as CAMEO root-19 war events, every sanction variant is root 17 —
# an "indicator" separating two futures only by action name would not
# separate them in GDELT. Each action therefore maps to its observable
# class: (root code, the parameters visible in the feed, whether the event
# is mutual — mutual events carry no direction in the news, so their
# actors are order-normalized).

OBSERVABLE = {
    # action            root  visible params  mutual
    'demand':            ('10', [0, 1],       False),
    'divert':            ('10', [0, 1],       False),  # reads as a manufactured dispute
    'condemn':           ('11', [0, 1],       False),
    'threaten':          ('13', [0, 1],       False),
    'impose-sanctions':  ('17', [0, 1],       False),
    'sanction-dependent': ('17', [0, 1],      False),
    'sanction-supplier': ('17', [0, 1],       False),
    'mobilize':          ('15', [0],          False),  # the adversary is a licence, not an aiming
    'back-ally':         ('15', [0, 1],       False),
    'attack':            ('19', [0, 1],       False),
    'strike':            ('19', [0, 1],       False),
    'join-war':          ('19', [0, 1],       False),
    'offensive':         ('19', [0, 1],       False),
    'consult':           ('04', [0, 1],       True),
    'mediate':           ('04', [0, 1, 2],    True),   # any brokered-talks trio reads alike
    'mediate-conflict':  ('04', [0, 1, 2],    True),
    'ceasefire':         ('08', [0, 1],       True),
    'deescalate':        ('08', [0, 1],       True),   # root-08 dyad events blur direction
    'negotiate':         ('05', [0, 1],       True),
    'provide-aid':       ('07', [0, 1],       False),
    'forge-ties':        ('06', [0, 1],       True),
    'protest':           ('14', [1],          False),  # domestic: the country alone
    'crackdown':         ('17', [0],          False),  # 175 repression; root column is 2-digit
    'concede':           ('08', [0],          False),
    # v8 de-escalation package
    'demobilize':        ('08', [0],          False),  # 0872 demobilize armed forces
    'recover':           ('06', [0],          False),  # weakest mapping: material-
                                                       # cooperation activity around
                                                       # the rebuilding country
    'lift-sanctions':    ('08', [0, 1],       False),  # 0841 ease economic sanctions;
                                                       # directional: imposer eases
}


def observable(name, params):
    """The news-feed signature of one grounded event: (root, actors)."""
    root, idxs, mutual = OBSERVABLE[name]
    actors = [params[i] for i in idxs]
    return (root, tuple(sorted(actors) if mutual else actors))


def leading_indicators(observable_seqs):
    """Per sequence: (step index, signature, ruled_out) for the earliest
    event ruling out the most sibling sequences — a fully unique event
    wins outright; on ties the earliest step wins (early divergence buys
    warning time). ruled_out == 0 means no event separates this future
    from its siblings at all (it differs only in where it lands). Returns
    None for an empty sequence."""
    indicators = []
    for i, seq in enumerate(observable_seqs):
        siblings = [set(s) for j, s in enumerate(observable_seqs) if j != i]
        best = None
        for t, sig in enumerate(seq):
            ruled_out = sum(1 for s in siblings if sig not in s)
            if best is None or ruled_out > best[2]:
                best = (t, sig, ruled_out)
                if ruled_out == len(siblings):
                    break
        indicators.append(best)
    return indicators


def stamp_indicators(scenarios):
    """Compute the portfolio's leading indicators and attach one record to
    each scenario (scenario.indicator; None when the plan is empty). Kept
    separate from Portfolio so the backtest can stamp its bare Scenario
    list too."""
    results = leading_indicators([s.observables for s in scenarios])
    for s, best in zip(scenarios, results):
        if best is None:
            continue
        t, (root, actors), ruled_out = best
        s.indicator = {
            'step':       t + 1,
            'action':     s.actions[t],
            'cameo_root': root,
            'actors':     list(actors),
            'mutual':     OBSERVABLE[s.plan.actions[t].action.name][2],
            'rules_out':  ruled_out,
            'of':         len(scenarios) - 1,
        }
        if s.tempo:   # timeframe on: the window this step is expected in
            when = s.tempo[t]
            s.indicator.update(expected_lo=when['lo'],
                               expected_day=when['day'],
                               expected_hi=when['hi'])

class Scenario:
    """Everything derived from one generated future. Construction replays
    the plan through the simulator and renders the prose pieces, so a
    Scenario is complete the moment it exists: the stratum it was generated
    under, the plan and its state trajectory, the final-state delta
    (outcome), and the narrator's headline/narrative/landing. The
    presentation methods return this future's slice of each output — the
    numbering stays with the caller, who knows the portfolio order."""

    def __init__(self, task, plan, stratum, narrator, timeframe=True):
        self.stratum = stratum
        self.plan    = plan
        self.states  = self._simulate(task, plan)
        self.actions = [str(a) for a in plan.actions]
        self.outcome = self._changed_facts(task, self.states[0], self.states[-1])
        self.observables = [observable(ai.action.name,
                                       [str(p) for p in ai.actual_parameters])
                            for ai in plan.actions]
        # cumulative calendar windows per step, from the tempo priors —
        # narration/scoring metadata only, never part of the class
        # identity. Plans from temporal mode carry their fitted calendar
        # (plan.tempo_spans); the typical day then follows it.
        # timeframe=False keeps the future timeless everywhere (briefs,
        # records, indicator expectations) — the standalone reasoner
        # (src/timeframe.py) can re-derive the windows later from the
        # recorded actions.
        self.tempo = (tempo.timeline([ai.action.name for ai in plan.actions],
                                     getattr(plan, 'tempo_spans', None))
                      if timeframe else None)
        self.indicator = None   # stamped by stamp_indicators (portfolio-relative)
        self.watch     = None   # its prose rendering, stamped by Portfolio
        self.tier      = None   # plausibility tier, stamped by the caller
        self.headline, self.narrative, self.landing = \
            narrator.brief(plan, self.states, stratum)
    
    def _simulate(self, task, plan):
        """Replay the plan; returns the state trajectory (initial state first)."""
        states = []
        with SequentialSimulator(task) as sim:
            state = sim.get_initial_state()
            states.append(state)
            for ai in plan.actions:
                assert sim.is_applicable(state, ai.action, ai.actual_parameters), \
                    f'generated action not applicable: {ai}'
                state = sim.apply(state, ai.action, ai.actual_parameters)
                states.append(state)
        return states

    def _changed_facts(self, task, init, final):
        """The final-state delta as fact strings, one direction per symmetric
        relation."""
        # relations are symmetric by invariant: report one direction per pair
        SYMMETRIC = {'neutral', 'tense', 'hostile', 'in-conflict', 'talks', 'partners'}
        changed = []
        for fluent in task.fluents:
            for exp in get_all_fluent_exp(task, fluent):
                args = [str(a) for a in exp.args]
                if fluent.name in SYMMETRIC and args != sorted(args):
                    continue
                before, after = init.get_value(exp), final.get_value(exp)
                if before == after:
                    continue
                if fluent.type.is_bool_type():
                    changed.append(str(exp) if after.is_true() else f'(not {exp})')
                else:
                    changed.append(f'{exp}: {before} -> {after}')
        return changed

    def to_dict(self):
        """The scenarios.json record: raw action strings kept for
        traceability."""
        return {
            'stratum':   self.stratum,
            'tier':      self.tier,
            'headline':  self.headline,
            'actions':   self.actions,
            'outcome':   self.outcome,
            'indicator': self.indicator,
            'narrative': self.narrative,
            'landing':   self.landing,
            'tempo':     self.tempo,
        }

    def timeline(self, number):
        """The console block: numbered events, the outcome delta, and the
        leading indicator (when stamped)."""
        lines  = [f"--- scenario {number} [{self.stratum}] {self.headline}"]
        lines += [f"  {t + 1:2}. {a}" for t, a in enumerate(self.actions)]
        lines += [f"  => {'; '.join(self.outcome)}"]
        if self.indicator:
            i = self.indicator
            lines += [f"  watch: {i['action']} @{i['step']} "
                      f"(CAMEO {i['cameo_root']}, rules out {i['rules_out']}/{i['of']})"]
        return "\n".join(lines)

    def brief_lines(self, number):
        """This future's briefs.md section, as markdown lines."""
        total = tempo.span(self.tempo)
        lines = [
            "",
            "---",
            "",
            f"## {number}. {self.headline}",
            "",
            f"*{self.stratum} · {len(self.actions)} events"
            + (f" · plausibility: {self.tier}" if self.tier else "")
            + (f" · spans {tempo.fmt_when(*total)}" if total else "") + "*",
            "",
            self.narrative,
            "",
            f"**Where it lands"
            + (f" — {tempo.fmt_when(*total)}" if total else "")
            + f".** {self.landing}",
        ]
        if self.watch:
            lines += ["", f"**Watch for.** {self.watch}"]
        return lines


class Portfolio:
    """The generated portfolio: the Scenarios plus what every future
    shares — the setting paragraph (a property of the problem, rendered
    once from its initial state) and the strata layout. Owns the
    portfolio-level presentation: numbered console timelines, the briefs.md
    document, and the scenarios.json sidecar. The task passed in is only
    read, so the caller can hand over the same parse it used elsewhere."""

    def __init__(self, task, scenarios, strata, horizon):
        self.scenarios = scenarios
        self.strata    = strata
        self.horizon   = horizon
        narrator = Narrator(task)
        with SequentialSimulator(task) as sim:
            self.setting = narrator.setting(sim.get_initial_state())
        # leading indicators are portfolio-relative: what discriminates a
        # future depends on its siblings, so they stamp here, not in Scenario
        stamp_indicators(scenarios)
        for s in scenarios:
            if s.indicator:
                s.watch = narrator.watch_line(
                    s.plan.actions[s.indicator['step'] - 1], s.indicator)
                if s.indicator['rules_out'] and 'expected_day' in s.indicator:
                    i = s.indicator
                    s.watch += (' Expected ' + tempo.fmt_when(
                        i['expected_lo'], i['expected_day'],
                        i['expected_hi']) + '.')

    def __len__(self):
        return len(self.scenarios)

    def timelines(self):
        """The console dump: every scenario's numbered timeline."""
        return "\n".join(s.timeline(i + 1)
                         for i, s in enumerate(self.scenarios))

    def briefs(self):
        """The briefs.md document: a header locating the shared board,
        then one brief per future."""
        lines = [
            "# Generated futures",
            "",
            f"*{len(self.scenarios)} diverse futures, {self.horizon} events "
            f"each, spanning {', '.join(name for name, _ in self.strata)}.*",
            "",
            f"**The board.** {self.setting}",
        ]
        for i, s in enumerate(self.scenarios):
            lines += s.brief_lines(i + 1)
        return "\n".join(lines) + "\n"

    def save(self, json_path, briefs_path):
        """Write the scenarios.json sidecar and the briefs.md document."""
        with open(json_path, "w") as f:
            json.dump([s.to_dict() for s in self.scenarios], f, indent=2)
        with open(briefs_path, "w") as f:
            f.write(self.briefs())
