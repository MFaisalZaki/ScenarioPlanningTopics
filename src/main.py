"""Generate diverse geopolitical futures with the FBI planner.

Pipeline: resolve the problem (the cameo-v5 toy file, a given file, or a
GDELT-grounded snapshot of the reported world), pick the stratification
scheme, run one FBI generation per stratum, replay each plan through the
simulator, and render the results as analyst briefs (src/briefs.md) plus
a raw-data sidecar (src/scenarios.json).
"""

import os
import json

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import SequentialSimulator, get_environment
get_environment().credits_stream = None

from behaviour_planning_smt.fbi.planner import ForbiddenBehaviorSMTPlanner



from plausible_fbi import make_fbi_plausible
from gdelt_grounding import GdeltGrounder
from narrate import Narrator
from scenario import Scenario

from utils import parse_args, render_briefs


CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DOMAIN      = os.path.join(CURRENT_DIR, "cameo-v5", "domain.pddl")

RELATION_FLUENTS = ['tense', 'cooperative', 'hostile', 'in-conflict']

# event groups whose ever-fired flags enter the behaviour signature with
# --arcs on: the decisive events a reader remembers a scenario by
ARCS_TRACK = [
    ['attack', [0, 1]], ['strike', [0, 1]], ['back-ally', [0, 1]],
    ['concede', [0]], ['crackdown', [0]], ['divert', [0]],
]

# strata are disjoint by construction (they partition the final-state
# space), so the union of the runs is behaviour-diverse without cross-run
# bookkeeping. Absolute strata suit an all-neutral start; delta strata are
# defined relative to the initial state, for worlds grounded mid-crisis.
ABSOLUTE_STRATA = [
    ('war',    {'require': ['in-conflict'], 'forbid': []}),
    ('crisis', {'require': ['hostile'],     'forbid': ['in-conflict']}),
    ('calm',   {'require': [],              'forbid': ['hostile', 'in-conflict']}),
]



def resolve_problem(args):
    """The problem PDDL path: as given, the toy default, or freshly
    GDELT-grounded (reporting the non-neutral dyads)."""
    if not args.gdelt:
        return args.problem or os.path.join(CURRENT_DIR, "cameo-v5", "problem.pddl")
    problem = os.path.join(CURRENT_DIR, "cameo-v5", "problem-real.pddl")
    stats = GdeltGrounder(args.gdelt, days=args.days, as_of=args.as_of).ground(problem)
    dyads = {d: s["status"] for d, s in stats.items() if d not in ("protests", "traits")}
    named = [f"{d} {s}" for d, s in dyads.items() if s != "neutral"]
    print(f"grounded {problem} from GDELT ({args.days}-day window)")
    print("  " + ("; ".join(named) if named else "all dyads neutral"))
    return problem

def pick_strata(scheme, task):
    """The stratum list for this problem: absolute for an all-neutral start,
    delta (new-war/escalation/resolution/frozen) for a grounded world.
    'resolution' only exists when a war is already standing."""
    init_rel = {f.fluent().name for f, v in task.explicit_initial_values.items()
                if v.is_true() and f.fluent().name in RELATION_FLUENTS}
    if scheme == "auto":
        scheme = "delta" if init_rel else "absolute"
    if scheme == "absolute":
        return "absolute", ABSOLUTE_STRATA
    delta  = ['new-war', 'escalation']
    delta += ['resolution'] if 'in-conflict' in init_rel else []
    delta += ['frozen']
    return "delta", [(name, {'delta': name}) for name in delta]


def generate(problem, strata, horizon, per_stratum, justified, arcs_on):
    """One FBI run per stratum; returns the Scenario objects."""
    scenarios = []
    for stratum, shape in strata:
        task = PDDLReader().parse_problem(DOMAIN, problem)
        dims  = []
        dims += [['ss',   {'fluents': RELATION_FLUENTS}]]
        dims += [['arcs', {'track': ARCS_TRACK}]] if arcs_on else []
        dims += [['shape', shape | {'full_horizon': True, 'no_vacuous_steps': True,
                                    'justified': justified,
                                    'signature_fluents': RELATION_FLUENTS}]]

        planner = ForbiddenBehaviorSMTPlanner(task, dims, horizon_length=horizon,
                                              horizon_planning_mode=True)
        plans   = planner.plan(per_stratum)
        if len(plans) < per_stratum:
            print(f"note: stratum '{stratum}' yielded {len(plans)}/{per_stratum} futures")

        narrator = Narrator(task)
        scenarios += [Scenario(task, plan, stratum, narrator) for plan in plans]
    return scenarios



def main(argv=None):
    args      = parse_args(argv)
    problem   = resolve_problem(args)
    justified = None if args.justified == "none" else args.justified

    make_fbi_plausible()

    scheme, strata = pick_strata(args.strata, PDDLReader().parse_problem(DOMAIN, problem))
    print(f"strata ({scheme}): {', '.join(name for name, _ in strata)}")

    scenarios = generate(problem, strata, args.horizon, args.per_stratum,
                         justified, args.arcs == "on")

    # the setting is a property of the problem, shared by every future
    setting_task = PDDLReader().parse_problem(DOMAIN, problem)
    with SequentialSimulator(setting_task) as sim:
        setting = Narrator(setting_task).setting(sim.get_initial_state())

    for i, s in enumerate(scenarios):
        print(s.timeline(i + 1))

    with open(os.path.join(CURRENT_DIR, "scenarios.json"), "w") as f:
        json.dump([s.to_dict() for s in scenarios], f, indent=2)
    with open(os.path.join(CURRENT_DIR, "briefs.md"), "w") as f:
        f.write(render_briefs(scenarios, setting, strata, args.horizon))
    print(f"\n{len(scenarios)} futures written to src/scenarios.json, briefs to src/briefs.md")


if __name__ == "__main__":
    main()
