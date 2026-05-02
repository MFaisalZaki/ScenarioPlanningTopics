import os

from unified_planning.shortcuts import Compiler, CompilationKind, OneshotPlanner


from narrative_problem import PDDLReader, PDDLWriter


current_dir = os.path.dirname(os.path.abspath(__file__))

domainname =  'space' #'Talk-of-the-Town-v1' #'hospital' #'basket' #'ark'  #'aladdin-npc'
domain  = os.path.join(current_dir, 'domains', domainname, 'domain.pddl')
problem = os.path.join(current_dir, 'domains', domainname, 'problem.pddl')
task = PDDLReader().parse_problem(domain, problem)

task_writer = PDDLWriter(task)
sandbox = os.path.join(current_dir, 'sandbox')
os.makedirs(sandbox, exist_ok=True)
task_writer.write_domain(os.path.join(sandbox, f'compiled-{domainname}.pddl'))
task_writer.write_problem(os.path.join(sandbox, f'compiled-{domainname}-problem.pddl'))

pass