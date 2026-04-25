import os

from unified_planning.shortcuts import CompilationKind, OneshotPlanner


from narrative_problem import PDDLReader

current_dir = os.path.dirname(os.path.abspath(__file__))


domainname =  'space' #'Talk-of-the-Town-v1' #'hospital' #'basket' #'ark'  #'aladdin-npc'
domain  = os.path.join(current_dir, 'domains', domainname, 'domain.pddl')
problem = os.path.join(current_dir, 'domains', domainname, 'problem.pddl')
task = PDDLReader().parse_problem(domain, problem)





pass