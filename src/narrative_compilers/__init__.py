

import unified_planning as up

from .narrative_state_update import TheoryOfMindCompiler

env = up.environment.get_environment()
env.factory.add_engine('theory-of-mind', 'narrative_compilers.narrative_state_update', 'TheoryOfMindCompiler')