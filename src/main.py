import os

from unified_planning.shortcuts import Compiler, CompilationKind, OneshotPlanner


from narrative_problem import PDDLReader, PDDLWriter
from narrative_compilers import (
    TheoryOfMindCompiler, 
    # FlatternExpressionsCompiler, 
    # ObservingRemoverCompiler, 
    # ConsentingRemoverCompiler,
    NarrativeGrounder,
)

current_dir = os.path.dirname(os.path.abspath(__file__))


domainname =  'space' #'Talk-of-the-Town-v1' #'hospital' #'basket' #'ark'  #'aladdin-npc'
domain  = os.path.join(current_dir, 'domains', domainname, 'domain.pddl')
problem = os.path.join(current_dir, 'domains', domainname, 'problem.pddl')
task = PDDLReader().parse_problem(domain, problem)

compilationlist = []
compilationlist.append(['theory-of-mind', CompilationKind.GROUNDING])
# compilationlist.append(['observing-remover', CompilationKind.GROUNDING])    # I have integrated this into the TOM compiler.
# compilationlist.append(['flattern-expressions', CompilationKind.GROUNDING]) # I have integrated this into the TOM compiler.
# compilationlist.append(['consenting-remover', CompilationKind.GROUNDING])   # This is a bad compiler. 
compilationlist.append(['up_quantifiers_remover', CompilationKind.QUANTIFIERS_REMOVING])
compilationlist.append(['narrative-grounder', CompilationKind.GROUNDING])


names = [name for name, _ in compilationlist]
compilationkinds = [kind for _, kind in compilationlist]

with Compiler(names=names, compilation_kinds=compilationkinds) as compiler:
    compiled_task = compiler.compile(task)

task_writer = PDDLWriter(compiled_task.problem)
sandbox = os.path.join(current_dir, 'sandbox')
os.makedirs(sandbox, exist_ok=True)
task_writer.write_domain(os.path.join(sandbox, f'compiled-{domainname}.pddl'))
task_writer.write_problem(os.path.join(sandbox, f'compiled-{domainname}-problem.pddl'))


import z3
from narrative_planner.basic import EncoderSequential

encoder = EncoderSequential(compiled_task.problem)
solver = z3.Solver(ctx=encoder.ctx)

horizon = 3
for i in range(horizon):

    f = encoder.encode(i)

    if i > 0:
        del f['initial']

    for k, v in f.items():
        if k in ['goal']: continue
        if v is not None:
            solver.add(v)

if solver.check() == z3.sat:
    plan = encoder.extract_plan(solver.model(), horizon)
    _states = plan.simulate()
else:
    plan = None

encoder.dumpProblem(solver, os.path.join(sandbox, f'{domainname}-encoded.smt2.txt'))

pass
