"""One generated future, wrapped: plan, trajectory, and analyst-ready prose."""
from unified_planning.model.fluent import get_all_fluent_exp
from unified_planning.shortcuts    import SequentialSimulator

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
        # relations are symmetric by invariant: report one direction per pair
        SYMMETRIC = {'cooperative', 'neutral', 'tense', 'hostile', 'in-conflict', 'talks'}
        
        """The final-state delta as fact strings, one direction per symmetric
        relation."""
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
