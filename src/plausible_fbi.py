"""Plausible-representative FBI planning: MaxSMT over the same encoding.

The FBI loop guarantees one future per behaviour class, but within a class
the SMT solver returns an arbitrary model — typically whatever it finds
first, which is how a broke country ends up gifting aid to a superpower.
This module keeps every hard constraint exactly as it is (plan encoding,
dimension formulas, forbidden-behaviour assumptions) and adds *weighted
soft penalties* on implausible moves via z3.Optimize: each check() then
returns the most plausible trajectory within the behaviour class being
explored. Diversity semantics are untouched — soft constraints never change
what counts as different, only which representative of a class is shown.

Penalties are situational: a move is penalised only in the state that makes
it absurd (aid is fine patron->client, absurd client->patron), so no action
is priced out of the states where it makes sense. Weights are relative
preferences within a behaviour class, not calibrated utilities.
"""

import z3
from itertools import chain

from behaviour_planning_smt.fbi.planner import ForbiddenBehaviorSMTPlanner
from behaviour_planning_smt.bss.behaviour_space import BehaviourSpaceSMT


class PlausibleBehaviourSpaceSMT(BehaviourSpaceSMT):
    """BehaviourSpaceSMT solving with z3.Optimize. Hard constraints are
    identical to the base class; soft_rules(task, encoder) contributes
    (penalty, weight, label) triples, asserted as add_soft(Not(penalty)).
    The base check() already tolerates Optimize (its max_memory guard),
    and Optimize.check accepts the FBI loop's assumption lists, so both
    generator phases run unchanged."""

    def __init__(self, task, features, soft_rules=None, **args):
        self._soft_rules = soft_rules
        super().__init__(task, features, **args)

    def __create_smt_solver__(self, formula):
        if self._soft_rules is None:
            return super().__create_smt_solver__(formula)
        solver = z3.Optimize(ctx=self.encoder.ctx)
        solver.add(formula)
        solver.add(list(chain.from_iterable(f.formula for f in self.features.values())))
        # self.task is the del-then-set-compiled task: still lifted, full
        # :init — what the rules need for statics (alliances, lifted names)
        for penalty, weight, _label in self._soft_rules(self.task, self.encoder):
            solver.add_soft(z3.Not(penalty), weight)
        return solver


class PlausibleFBIPlanner(ForbiddenBehaviorSMTPlanner):
    """ForbiddenBehaviorSMTPlanner over a PlausibleBehaviourSpaceSMT."""

    def __init__(self, task, features, soft_rules=None, **args):
        self.solver_timeout     = 300000
        self.solver_memorylimit = 16000
        self.plan_set           = set()
        self.behaviour_space    = PlausibleBehaviourSpaceSMT(task, features, soft_rules, **args)
        self.ctx                = self.behaviour_space.encoder.ctx


def cameo_soft_rules(task, encoder):
    """Situational implausibility penalties for the cameo domain, targeting
    the absurdities observed in unweighted output:

      backwards-aid (4)   provide-aid while the giver is not economically
                          superior — patronage flows patron -> client
      wartime-gift  (3)   provide-aid to a non-ally while the giver has an
                          ongoing war of its own to fund
      divert-at-ally (3)  manufacturing a diversionary dispute with one's
                          own ally
      broke-sanctions (2) imposing sanctions from an economy at or below
                          the mobilization floor

    Returns [(penalty_expr, weight, label)]; a penalty fires per step, so
    repeated implausible moves accumulate cost.
    """
    countries = [o.name for o in task.all_objects if o.type.name == 'country']
    allied = {tuple(str(a) for a in f.args)
              for f, v in task.explicit_initial_values.items()
              if f.is_fluent_exp() and f.fluent().name == 'allied' and v.is_true()}

    # grounded action keys are '<lifted>_<obj>_<obj>...'; longest lifted
    # name first so 'mediate-conflict' wins over 'mediate'
    lifted = sorted((a.name for a in task.actions), key=len, reverse=True)

    def parse(key):
        for name in lifted:
            if key.startswith(name + '_'):
                return name, key[len(name) + 1:].split('_')
        return None, []

    def econ(c):
        return encoder.up_fluent_to_z3.get(f'economy_{c}')

    def at_war(c, t):
        terms = [steps[t] for x in countries if x != c
                 if (steps := encoder.up_fluent_to_z3.get(f'in-conflict_{c}_{x}')) is not None]
        return z3.Or(terms) if terms else None

    action_steps = len(next(iter(encoder.up_actions_to_z3.values())))
    rules = []
    for key, avars in encoder.up_actions_to_z3.items():
        name, params = parse(key)
        if name == 'provide-aid':
            giver, taker = params
            eg, et = econ(giver), econ(taker)
            for t in range(action_steps - 1):
                if eg is not None and et is not None:
                    rules.append((z3.And(avars[t], eg[t] <= et[t]), 4,
                                  f'backwards-aid {key}@{t}'))
                if (giver, taker) not in allied:
                    war = at_war(giver, t)
                    if war is not None:
                        rules.append((z3.And(avars[t], war), 3,
                                      f'wartime-gift {key}@{t}'))
        elif name == 'impose-sanctions':
            eg = econ(params[0])
            if eg is not None:
                for t in range(action_steps - 1):
                    rules.append((z3.And(avars[t], eg[t] <= 2), 2,
                                  f'broke-sanctions {key}@{t}'))
        elif name == 'divert':
            if (params[0], params[1]) in allied:
                for t in range(action_steps - 1):
                    rules.append((avars[t], 3, f'divert-at-ally {key}@{t}'))
    return rules
