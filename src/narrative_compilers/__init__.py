

import unified_planning as up

from .narrative_tom import TheoryOfMindCompiler
from .narrative_flattern import FlatternExpressionsCompiler

env = up.environment.get_environment()
env.factory.add_engine('theory-of-mind', 'narrative_compilers.narrative_tom', 'TheoryOfMindCompiler')
env.factory.add_engine('flattern-expressions', 'narrative_compilers.narrative_flattern', 'FlatternExpressionsCompiler')