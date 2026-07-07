"""Rationality labelling for FBI scenarios via the ABM encoding.

The FBI planner proposes diverse futures; this module asks, per future, "is
this final state reachable by mutually-greedy rational play?" and labels it.

Pipeline per scenario:
  1. simulate the FBI plan (as action strings) on a fresh parse of the task
     to obtain its final state;
  2. turn the final state into a delta-style goal: the conjunction of every
     grounded fluent whose value differs from the initial state;
  3. solve that goal with the ABM encoding under R2 with compatible
     alternatives (myopic best response, alternatives restricted to moves
     compatible with what the others actually fired) — SAT means the future
     is reachable by rational play within the horizon, UNSAT means it is not.

The ABM machinery lives in ../../abm-approach and is imported from there.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "abm-approach"))

from unified_planning.io import PDDLReader
from unified_planning.model.fluent import get_all_fluent_exp
from unified_planning.shortcuts import And, SequentialSimulator

from pypmt.encoders.utilities import str_repr

from abm import ABMSolver

# protest is the population's move, not the state's; the "first agent-typed
# parameter" ownership rule would hand it to the country being protested.
ENV_ACTIONS = ("protest",)

# Per-actor utility weights over cameo-toy state fluents, in the pattern
# style of ma-approach/src/utility.py: "a" is the agent whose utility is
# computed, "o" any other object (countries and groups alike).
STATE_WEIGHTS = {
    ("cooperative", ("a", "o")): 2,
    ("cooperative", ("o", "a")): 1,
    ("tense",       ("a", "o")): -1,
    ("tense",       ("o", "a")): -1,
    ("hostile",     ("a", "o")): -2,
    ("hostile",     ("o", "a")): -2,
    ("in-conflict", ("a", "o")): -3,   # war is costly even for the initiator
    ("in-conflict", ("o", "a")): -5,   # being attacked is worse
    ("talks",       ("a", "o")): 1,
    ("sanctions",   ("a", "o")): 1,    # coercive leverage
    ("sanctions",   ("o", "a")): -2,
    ("aid",         ("a", "o")): -1,   # cost of giving
    ("aid",         ("o", "a")): 2,
    ("mobilized",   ("a",)): -1,       # upkeep
    ("protesting",  ("o", "a")): -2,   # domestic unrest
    ("repressed",   ("o", "a")): -1,
    ("discontent",  ("o", "a")): -1,
    ("reformed",    ("a",)): -1,       # reforms are costly
}

# Immediate political payoffs not visible in the state fluents (domestic
# audience effects, prestige). Added to the state self-delta; tuned so that
# escalation is individually rational (demand pays; threaten ties consult, so
# both are weakly-best responses under tension), war pays for a mobilized
# aggressor (attack strictly dominates once available — a mobilized hostile
# standoff has no rational restraint, making "armed but never fired" finals
# unreachable), and conceding to protesters strictly beats repressing them.
ACTION_BONUS = {
    "demand": 2,
    "threaten": 3,
    "mobilize": 2,
    "attack": 3,
    "condemn": 2,
    "mediate": 1,
    "mediate-conflict": 1,
}


def _matches(fluent_exp, pattern_args, agent):
    args = fluent_exp.args
    if len(args) != len(pattern_args):
        return False
    for arg, spec in zip(args, pattern_args):
        name = str(arg)
        if spec == "a":
            if name != agent:
                return False
        elif spec == "o":
            if name == agent:
                return False
        elif name != spec:
            return False
    return True


def _action_self_delta(action, agent):
    """Static effect of a grounded action's own updates on its owner's
    utility. Boolean assigns are counted as flips whether or not the fluent
    held — the same approximation ma-approach/src/utility.py makes."""
    delta = 0
    for eff in action.effects:
        fluent_name = eff.fluent.fluent().name
        for (pattern_name, pattern_args), weight in STATE_WEIGHTS.items():
            if pattern_name != fluent_name or not _matches(eff.fluent, pattern_args, agent):
                continue
            if eff.value.is_true():
                delta += weight
            elif eff.value.is_false():
                delta -= weight
    return delta


def grounded_payoff(action, owner, lifted_name):
    """Immediate payoff of a grounded action to its owner: state self-delta
    plus political bonus. Shared by the ABM payoff callable and the
    DominatedMoves behaviour dimension."""
    return _action_self_delta(action, owner) + ACTION_BONUS.get(lifted_name, 0)


_payoff_cache = {}


def toy_payoffs(encoder, action, t):
    """Payoff callable for EncoderABM: constant per grounded action, so
    R1/R2 constant-fold."""
    key = str_repr(action)
    if key not in _payoff_cache:
        owner = encoder.agent_of.get(key)
        if owner is None:
            _payoff_cache[key] = 0
        else:
            _payoff_cache[key] = grounded_payoff(action, owner,
                                                 encoder.lifted_name_of.get(key))
    return _payoff_cache[key]


def parse_action(problem, text):
    """'demand(alden, borvia)' -> (action, actual parameters)"""
    m = re.fullmatch(r"\s*([\w-]+)\s*\((.*)\)\s*", text)
    if not m:
        raise ValueError(f"cannot parse action: {text!r}")
    name = m.group(1)
    args = [a.strip() for a in m.group(2).split(",") if a.strip()]
    action = problem.action(name)
    params = tuple(problem.object(a) for a in args)
    return action, params


def final_state_delta(problem, action_strs):
    """Simulate the action sequence from the initial state and return the
    delta as UP conjuncts: every grounded fluent whose final value differs
    from its initial one (statics drop out by construction)."""
    em = problem.environment.expression_manager
    with SequentialSimulator(problem) as sim:
        init = state = sim.get_initial_state()
        for text in action_strs:
            action, params = parse_action(problem, text)
            assert sim.is_applicable(state, action, params), \
                f"scenario action not applicable: {text}"
            state = sim.apply(state, action, params)
        conjuncts = []
        for fluent in problem.fluents:
            for exp in get_all_fluent_exp(problem, fluent):
                before, after = init.get_value(exp), state.get_value(exp)
                if before != after:
                    conjuncts.append(exp if after.is_true() else em.Not(exp))
    return conjuncts


def label_scenario(domain_path, problem_path, action_strs, horizon,
                   rationality=("R2",)):
    """Label one FBI scenario. Returns a dict with the scenario's changed
    facts, the rationality verdict, and (when rational) a witness run."""
    problem = PDDLReader().parse_problem(str(domain_path), str(problem_path))
    conjuncts = final_state_delta(problem, action_strs)

    problem.clear_goals()
    problem.add_goal(And(conjuncts))
    solver = ABMSolver(problem, agent_type="country",
                       rationality=rationality, payoffs=toy_payoffs,
                       environment_actions=ENV_ACTIONS,
                       r2_compatible_alternatives=True)
    run = solver.solve(horizon)

    return {
        "actions": list(action_strs),
        "changed": [str(c) for c in conjuncts],
        "rational": run is not None,
        "witness": [str(e) for e in run.events] if run is not None else None,
    }
