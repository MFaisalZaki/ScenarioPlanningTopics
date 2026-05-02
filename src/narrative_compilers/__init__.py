

import unified_planning as up


from .theory_of_mind import TheoryOfMindCompiler
from .narrative_grounder import NarrativeGrounder

env = up.environment.get_environment()
env.factory.add_engine('theory-of-mind',     'narrative_compilers.theory_of_mind',     'TheoryOfMindCompiler')
env.factory.add_engine('narrative-grounder', 'narrative_compilers.narrative_grounder', 'NarrativeGrounder')
