import os

from narrative_up_ext import exts, PDDLReader
from unified_planning.shortcuts import Compiler
from utilities import list_storydomains

import narrative_up_compliers

import unified_planning as up
env = up.environment.get_environment()

from unified_planning.shortcuts import CompilationKind, OneshotPlanner

current_dir = os.path.dirname(os.path.abspath(__file__))

domains = list_storydomains(os.path.join(current_dir, 'domains'))


compilationlist = []
compilationlist.append(['intention-remover', CompilationKind.GROUNDING])
compilationlist.append(["up_quantifiers_remover", CompilationKind.QUANTIFIERS_REMOVING])
compilationlist.append(["up_disjunctive_conditions_remover", CompilationKind.DISJUNCTIVE_CONDITIONS_REMOVING])

names = [name for name, _ in compilationlist]
compilationkinds = [kind for _, kind in compilationlist]


# # sanity check
# for domain in domains:
#     try:
    
#         task = PDDLReader().parse_problem(domain['domainfile'], domain['problemfile'])
#         with Compiler(names=names, compilation_kinds=compilationkinds) as compiler:
#             compiled_task = compiler.compile(task)
#         pass
#     except Exception as e:
#         print(f"Error processing domain {domain['domainfile']}: {e}")
#     finally:
#         pass

# buggy: 'heist'
# not supported negated intentions: 'western'

domainname =  'aladdin-npc' #'Talk-of-the-Town-v1' #'hospital' #'basket' #'ark'  #'aladdin-npc'
domain  = os.path.join(current_dir, 'domains', domainname, 'domain.pddl')
problem = os.path.join(current_dir, 'domains', domainname, 'problem.pddl')
task = PDDLReader().parse_problem(domain, problem)


# from narrative_up_compliers import CompilationKind as NarrativeCompilationKind





with Compiler(names=names, compilation_kinds=compilationkinds) as compiler:
    compiled_task = compiler.compile(task)

import up_symk

with OneshotPlanner(name='symk', params={}) as planner:
    result   = planner.solve(compiled_task.problem)

sandbox = os.path.join(current_dir, 'sandbox')
os.makedirs(sandbox, exist_ok=True)

from unified_planning.io import PDDLWriter
task_writer = PDDLWriter(compiled_task.problem)

task_writer.write_domain(os.path.join(sandbox, f'compiled-{domainname}.pddl'))


pass