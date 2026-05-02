

import unified_planning as up


from .theory_of_mind import TheoryOfMindCompiler

env = up.environment.get_environment()
env.factory.add_engine('theory-of-mind', 'narrative_compilers.theory_of_mind', 'TheoryOfMindCompiler')
