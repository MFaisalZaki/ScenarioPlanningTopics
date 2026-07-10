"""Generated futures, wrapped: Scenario is one future (plan, trajectory,
and analyst-ready prose); Portfolio is the collection plus everything the
futures share — the board, the numbering, and the output documents."""
import json

from unified_planning.model.fluent import get_all_fluent_exp
from unified_planning.shortcuts    import SequentialSimulator

from narrate import Narrator

class Scenario:
    """Everything derived from one generated future. Construction replays
    the plan through the simulator and renders the prose pieces, so a
    Scenario is complete the moment it exists: the stratum it was generated
    under, the plan and its state trajectory, the final-state delta
    (outcome), and the narrator's headline/narrative/landing. The
    presentation methods return this future's slice of each output — the
    numbering stays with the caller, who knows the portfolio order."""

    def __init__(self, task, plan, stratum, narrator):
        self.stratum = stratum
        self.plan    = plan
        self.states  = self._simulate(task, plan)
        self.actions = [str(a) for a in plan.actions]
        self.outcome = self._changed_facts(task, self.states[0], self.states[-1])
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
        SYMMETRIC = {'cooperative', 'neutral', 'tense', 'hostile', 'in-conflict', 'talks'}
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
            'headline':  self.headline,
            'actions':   self.actions,
            'outcome':   self.outcome,
            'narrative': self.narrative,
            'landing':   self.landing,
        }

    def timeline(self, number):
        """The console block: numbered events, then the outcome delta."""
        lines  = [f"--- scenario {number} [{self.stratum}] {self.headline}"]
        lines += [f"  {t + 1:2}. {a}" for t, a in enumerate(self.actions)]
        lines += [f"  => {'; '.join(self.outcome)}"]
        return "\n".join(lines)

    def brief_lines(self, number):
        """This future's briefs.md section, as markdown lines."""
        return [
            "",
            "---",
            "",
            f"## {number}. {self.headline}",
            "",
            f"*{self.stratum} · {len(self.actions)} events*",
            "",
            self.narrative,
            "",
            f"**Where it lands.** {self.landing}",
        ]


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
        with SequentialSimulator(task) as sim:
            self.setting = Narrator(task).setting(sim.get_initial_state())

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
