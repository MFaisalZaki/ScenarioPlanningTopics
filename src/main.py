import os
from unified_planning.io import PDDLReader, PDDLWriter
from behaviour_planning_smt.fbi.planner import ForbiddenBehaviorSMTPlanner
from behaviour_planning_smt.bss.behaviour_space import features_map

from bspace_dims import StatesStatus


currentdir = os.path.dirname(os.path.abspath(__file__))
domain     = os.path.join(currentdir, "cameo-v3", "domain.pddl")
problem    = os.path.join(currentdir, "cameo-v3", "problem.pddl")

task = PDDLReader().parse_problem(domain, problem)

k = 5 # set the number of required plans
q = 1.0 # set the quality bound 1.0 for optimal plans only.

features_map['ss'] = StatesStatus

# 1. Construct the planner's parameters:
# - define the behaviour space's dimensions 
dims  = []
dims += [['ss', {'fluents': ['tense', 'cooperative', 'hostile', 'in-conflict']}]]

# 2. Run the planner.
planner = ForbiddenBehaviorSMTPlanner(task, dims, horizon_length=5, horizon_planning_mode=True)
plans   = planner.plan(100)


pass



