import os
from unified_planning.io import PDDLReader, PDDLWriter
from behaviour_planning_smt.fbi.planner import ForbiddenBehaviorSMTPlanner

currentdir = os.path.dirname(os.path.abspath(__file__))
domain     = os.path.join(currentdir, "cameo-v3", "domain.pddl")
problem    = os.path.join(currentdir, "cameo-v3", "problem.pddl")

task = PDDLReader().parse_problem(domain, problem)

k = 5 # set the number of required plans
q = 1.0 # set the quality bound 1.0 for optimal plans only.

# 1. Construct the planner's parameters:
# - define the behaviour space's dimensions 
dims  = []

# SYNATX FOR THE RESOURCES FILE:
# (:resource NAME MINVALUE MAXVALUE STEPSIZE)
# Example for the rover domain
# (:resource rover0 0 100 5)
# (:resource rover1 0 100 5)
# (:resource rover2 0 100 5)
#dims += [['ru', 'PATH-TO-RESOURCES-FILE']]
# {, 'use_pypmt': True, 'quality-bound': q}
# 2. Run the planner.
planner = ForbiddenBehaviorSMTPlanner(task, dims, horizon_length=10 )
plans   = planner.plan(k)


pass

