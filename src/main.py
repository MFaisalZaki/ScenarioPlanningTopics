import os

from unified_planning.shortcuts import Compiler, CompilationKind, OneshotPlanner


from narrative_problem import PDDLReader
from narrative_compilers import TheoryOfMindCompiler

current_dir = os.path.dirname(os.path.abspath(__file__))


domainname =  'space' #'Talk-of-the-Town-v1' #'hospital' #'basket' #'ark'  #'aladdin-npc'
domain  = os.path.join(current_dir, 'domains', domainname, 'domain.pddl')
problem = os.path.join(current_dir, 'domains', domainname, 'problem.pddl')
task = PDDLReader().parse_problem(domain, problem)

compilationlist = []
compilationlist.append(['theory-of-mind', CompilationKind.GROUNDING])

names = [name for name, _ in compilationlist]
compilationkinds = [kind for _, kind in compilationlist]

with Compiler(names=names, compilation_kinds=compilationkinds) as compiler:
    compiled_task = compiler.compile(task)


pass