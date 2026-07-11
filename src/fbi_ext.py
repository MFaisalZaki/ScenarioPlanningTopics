"""Plausible-representative FBI planning: MaxSMT over the same encoding.

The FBI loop guarantees one future per behaviour class, but within a class
the SMT solver returns an arbitrary model — typically whatever it finds
first, which is how a broke country ends up gifting aid to a superpower.
init_fbi() keeps every hard constraint exactly as it is (plan
encoding, dimension formulas, forbidden-behaviour assumptions) and adds
*weighted soft penalties* on implausible moves via z3.Optimize: each
check() then returns the most plausible trajectory within the behaviour
class being explored. Diversity semantics are untouched — soft constraints
never change what counts as different, only which representative of a
class is shown.

There is no separate planner class: init_fbi() overrides
BehaviourSpaceSMT.__create_smt_solver__ in place (the one method the FBI
planner delegates solver construction to), so every
ForbiddenBehaviorSMTPlanner built afterwards solves with the soft rules.
Call it once at startup, before constructing planners.

Penalties are situational: a move is penalised only in the state that makes
it absurd (aid is fine patron->client, absurd client->patron), so no action
is priced out of the states where it makes sense. Weights are relative
preferences within a behaviour class, not calibrated utilities.
"""

import z3
from itertools import chain, combinations

from behaviour_planning_smt.bss.behaviour_space import features_map
from behaviour_planning_smt.bss.behaviour_space import BehaviourSpaceSMT
from behaviour_planning_smt.fbi.planner         import ForbiddenBehaviorSMTPlanner

from bspace_dims import StatesStatus, ScenarioShape, EventArcs, parse_grounded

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
                          the mobilization floor (any variant: the plain
                          package or the v7 dependence-priced severings)
      flip-flop (1)       a dyad re-entering a relation level it already
                          held — padding cycles (demand -> negotiate ->
                          demand) pay per oscillation, so the acyclic
                          representative wins within a behaviour class,
                          while genuine flare-up arcs stay admissible

    Returns [(penalty_expr, weight, label)]; a penalty fires per step, so
    repeated implausible moves accumulate cost.
    """
    countries = [o.name for o in task.all_objects if o.type.name == 'country']
    allied = {tuple(str(a) for a in f.args)
              for f, v in task.explicit_initial_values.items()
              if f.is_fluent_exp() and f.fluent().name == 'allied' and v.is_true()}

    # longest lifted name first so 'mediate-conflict' wins over 'mediate';
    # parse_grounded drops the disjunct index the disjunctive-conditions
    # remover inserts after the name, so rules cover every variant
    lifted = sorted((a.name for a in task.actions), key=len, reverse=True)

    def parse(key):
        return parse_grounded(key, lifted)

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
        elif name in ('impose-sanctions', 'sanction-dependent',
                      'sanction-supplier'):
            eg = econ(params[0])
            if eg is not None:
                for t in range(action_steps - 1):
                    rules.append((z3.And(avars[t], eg[t] <= 2), 2,
                                  f'broke-sanctions {key}@{t}'))
        elif name == 'divert':
            if (params[0], params[1]) in allied:
                for t in range(action_steps - 1):
                    rules.append((avars[t], 3, f'divert-at-ally {key}@{t}'))

    # flip-flop damping: penalize a dyad ENTERING a relation level it held
    # at any earlier step (entering = false at t-1, true at t; the initial
    # state counts as having held it). One flare-and-settle arc pays once,
    # a demand->negotiate->demand oscillation pays per lap — a hard
    # no-revisit constraint would kill genuine ceasefire-then-flare-up
    # stories, a soft one only stops them from being filler.
    RELATION_LEVELS = ['neutral', 'tense', 'hostile', 'in-conflict', 'partners']
    for ca, cb in combinations(countries, 2):
        for level in RELATION_LEVELS:
            steps = encoder.up_fluent_to_z3.get(f'{level}_{ca}_{cb}')
            if steps is None:
                continue
            for t in range(2, len(steps)):
                rules.append((z3.And(steps[t], z3.Not(steps[t - 1]),
                                     z3.Or(steps[:t - 1])),
                              1, f'flip-flop {level}_{ca}_{cb}@{t}'))
    return rules


def init_fbi(soft_rules=cameo_soft_rules):
    """Make every FBI planner solve with MaxSMT plausibility penalties, in
    place. Overrides BehaviourSpaceSMT.__create_smt_solver__ with an
    Optimize-backed twin: hard constraints are added exactly as the
    original does, then soft_rules(task, encoder) contributes
    (penalty, weight, label) triples asserted as add_soft(Not(penalty)).
    The base check() already tolerates Optimize (its max_memory guard),
    and Optimize.check accepts the FBI loop's assumption lists, so both
    generator phases run unchanged."""

    # wire the custom dimensions and the plausibility layer into the FBI
    # machinery once, before any planner is built: every behaviour class is
    # represented by its most plausible trajectory
    features_map['ss']    = StatesStatus
    features_map['shape'] = ScenarioShape
    features_map['arcs']  = EventArcs
    
    def __create_smt_solver__(self, formula):
        solver = z3.Optimize(ctx=self.encoder.ctx)
        solver.add(formula)
        solver.add(list(chain.from_iterable(f.formula for f in self.features.values())))
        # self.task is the del-then-set-compiled task: still lifted, full
        # :init — what the rules need for statics (alliances, lifted names)
        for penalty, weight, _label in soft_rules(self.task, self.encoder):
            solver.add_soft(z3.Not(penalty), weight)
        return solver

    BehaviourSpaceSMT.__create_smt_solver__ = __create_smt_solver__
