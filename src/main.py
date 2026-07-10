import os
import json
import argparse
from unified_planning.io import PDDLReader
from unified_planning.model.fluent import get_all_fluent_exp
from unified_planning.shortcuts import SequentialSimulator, get_environment
get_environment().credits_stream = None

from behaviour_planning_smt.fbi.planner import ForbiddenBehaviorSMTPlanner
from behaviour_planning_smt.bss.behaviour_space import features_map

from bspace_dims import StatesStatus, ScenarioShape, EventArcs
from plausible_fbi import PlausibleFBIPlanner, cameo_soft_rules
from gdelt_grounding import ground
from narrate import render_setting, render_brief


currentdir = os.path.dirname(os.path.abspath(__file__))
domain     = os.path.join(currentdir, "cameo-v5", "domain.pddl")

ap = argparse.ArgumentParser(
    description="Generate diverse geopolitical futures with the FBI planner")
ap.add_argument("problem", nargs="?", default=None,
                help="problem PDDL file (default: the cameo-v5 toy problem)")
ap.add_argument("--gdelt", nargs="+", metavar="CC",
                help="ground the problem from real GDELT event data for these "
                     "country codes (e.g. --gdelt USA CHN RUS UKR POL BLR), "
                     "then generate from the world as reported")
ap.add_argument("--days", type=int, default=7,
                help="GDELT lookback window in days (with --gdelt)")
ap.add_argument("--as-of", default=None, metavar="YYYY-MM-DD",
                help="anchor the GDELT window at this date instead of today "
                     "(reproducible regeneration from cache; with --gdelt)")
ap.add_argument("--horizon", type=int, default=10, help="events per future")
ap.add_argument("--per-stratum", type=int, default=2,
                help="futures generated per escalation stratum")
ap.add_argument("--justified", choices=["outcome", "signature", "none"],
                default="outcome",
                help="causal-chain justification mode: every event must leave "
                     "a mark ('signature' forces chains to end in the "
                     "relation vector)")
ap.add_argument("--plausibility", choices=["soft", "off"], default="soft",
                help="'soft' (default) solves with MaxSMT penalties on "
                     "implausible moves, so each behaviour class is "
                     "represented by its most plausible trajectory; 'off' "
                     "returns the solver's arbitrary pick")
ap.add_argument("--arcs", choices=["on", "off"], default="on",
                help="path-aware diversity: include per-future event arcs "
                     "(who invaded whom, how domestic crises resolved) in "
                     "the behaviour signature, so futures differ as stories, "
                     "not only as end-states")
ap.add_argument("--strata", choices=["auto", "absolute", "delta"],
                default="auto",
                help="stratification scheme: 'absolute' severity strata "
                     "(war/crisis/calm over the final state), 'delta' strata "
                     "relative to the initial state (new-war/escalation/"
                     "resolution/frozen — for grounded worlds, where an "
                     "inherited war makes absolute strata vacuous); 'auto' "
                     "picks delta iff some dyad starts non-neutral")
args = ap.parse_args()
if args.gdelt and args.problem:
    ap.error("pass either a problem file or --gdelt, not both")

if args.gdelt:
    problem = os.path.join(currentdir, "cameo-v5", "problem-real.pddl")
    stats = ground(args.gdelt, args.days, problem, args.as_of)
    dyads = {d: s["status"] for d, s in stats.items()
             if d not in ("protests", "traits")}
    named = [f"{d} {s}" for d, s in dyads.items() if s != "neutral"]
    print(f"grounded {problem} from GDELT ({args.days}-day window)")
    print("  " + ("; ".join(named) if named else "all dyads neutral"))
else:
    problem = args.problem or os.path.join(currentdir, "cameo-v5", "problem.pddl")

horizon     = args.horizon
per_stratum = args.per_stratum
justified   = None if args.justified == "none" else args.justified

features_map['ss']    = StatesStatus
features_map['shape'] = ScenarioShape
features_map['arcs']  = EventArcs

relation_fluents = ['tense', 'cooperative', 'hostile', 'in-conflict']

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
absolute_strata = [
    ('war',    {'require': ['in-conflict'], 'forbid': []}),
    ('crisis', {'require': ['hostile'],     'forbid': ['in-conflict']}),
    ('calm',   {'require': [],              'forbid': ['hostile', 'in-conflict']}),
]


def pick_strata(scheme, task):
    """The stratum list for this problem: absolute for an all-neutral start,
    delta (new-war/escalation/resolution/frozen) for a grounded world.
    'resolution' only exists when a war is already standing."""
    init_rel = {f.fluent().name for f, v in task.explicit_initial_values.items()
                if v.is_true() and f.fluent().name in relation_fluents}
    if scheme == "auto":
        scheme = "delta" if init_rel else "absolute"
    if scheme == "absolute":
        return "absolute", absolute_strata
    delta = ['new-war', 'escalation']
    delta += ['resolution'] if 'in-conflict' in init_rel else []
    delta += ['frozen']
    return "delta", [(name, {'delta': name}) for name in delta]

# relations are symmetric by invariant: report one direction per pair
SYMMETRIC = {'cooperative', 'neutral', 'tense', 'hostile', 'in-conflict', 'talks'}


def simulate(task, plan):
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


def changed_facts(task, init, final):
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


scheme, strata = pick_strata(args.strata, PDDLReader().parse_problem(domain, problem))
print(f"strata ({scheme}): {', '.join(name for name, _ in strata)}")

scenarios = []
for stratum, shape in strata:
    task = PDDLReader().parse_problem(domain, problem)
    dims  = []
    dims += [['ss', {'fluents': relation_fluents}]]
    dims += [['arcs', {'track': ARCS_TRACK}]] if args.arcs == "on" else []
    dims += [['shape', shape | {'full_horizon': True, 'no_vacuous_steps': True,
                                'justified': justified,
                                'signature_fluents': relation_fluents}]]

    if args.plausibility == "soft":
        planner = PlausibleFBIPlanner(task, dims, soft_rules=cameo_soft_rules,
                                      horizon_length=horizon, horizon_planning_mode=True)
    else:
        planner = ForbiddenBehaviorSMTPlanner(task, dims, horizon_length=horizon, horizon_planning_mode=True)
    plans   = planner.plan(per_stratum)
    if len(plans) < per_stratum:
        print(f"note: stratum '{stratum}' yielded {len(plans)}/{per_stratum} futures")

    for plan in plans:
        states = simulate(task, plan)
        headline, narrative, landing = render_brief(task, plan, states, stratum)
        scenarios.append({
            'stratum':   stratum,
            'headline':  headline,
            'actions':   [str(a) for a in plan.actions],
            'outcome':   changed_facts(task, states[0], states[-1]),
            'narrative': narrative,
            'landing':   landing,
        })

# the setting is a property of the problem, shared by every future
setting_task = PDDLReader().parse_problem(domain, problem)
with SequentialSimulator(setting_task) as sim:
    setting = render_setting(setting_task, sim.get_initial_state())

for i, s in enumerate(scenarios):
    print(f"--- scenario {i + 1} [{s['stratum']}] {s['headline']}")
    for t, a in enumerate(s['actions']):
        print(f"  {t + 1:2}. {a}")
    print(f"  => {'; '.join(s['outcome'])}")

briefs = [
    "# Generated futures",
    "",
    f"*{len(scenarios)} diverse futures, {horizon} events each, spanning "
    f"{', '.join(name for name, _ in strata)}.*",
    "",
    f"**The board.** {setting}",
]
for i, s in enumerate(scenarios):
    briefs += [
        "",
        "---",
        "",
        f"## {i + 1}. {s['headline']}",
        "",
        f"*{s['stratum']} · {len(s['actions'])} events*",
        "",
        s['narrative'],
        "",
        f"**Where it lands.** {s['landing']}",
    ]

with open(os.path.join(currentdir, "scenarios.json"), "w") as f:
    json.dump(scenarios, f, indent=2)
with open(os.path.join(currentdir, "briefs.md"), "w") as f:
    f.write("\n".join(briefs) + "\n")
print(f"\n{len(scenarios)} futures written to src/scenarios.json, briefs to src/briefs.md")
