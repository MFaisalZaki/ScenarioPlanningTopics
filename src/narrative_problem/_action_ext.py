import unified_planning as up
from unified_planning.model.action import (
    InstantaneousAction,
    Union,
    Action,
    PreconditionMixin,
    UntimedEffectMixin,
    List,
    Optional,
    OrderedDict,
    Environment,
    UPUnboundedVariablesError
)


def __init_narrative_action_ext__(self,
        _name: str,
        _parameters: Optional["OrderedDict[str, up.model.types.Type]"] = None,
        _env: Optional[Environment] = None,
        **kwargs: "up.model.types.Type",
    ):
        Action.__init__(self, _name, _parameters, _env, **kwargs)
        PreconditionMixin.__init__(self, _env)
        UntimedEffectMixin.__init__(self, _env)
        self._consenting_actors = list()
        self._observing_preconditions = list()

def _instantaneous_add_agent(self,
    agent: Union[
    "up.model.fnode.FNode",
    "up.model.fluent.Fluent",
    "up.model.parameter.Parameter",
    bool,
],
):
    # add the agent and its index based on its position in the parameters list.
    if agent not in self._consenting_actors:
        self._consenting_actors.extend(filter(lambda e: str(agent) == e[1].name, enumerate(self.parameters)))


def add_observing(
    self,
    precondition: Union[
        "up.model.fnode.FNode",
        "up.model.fluent.Fluent",
        "up.model.parameter.Parameter",
        bool,
    ],
):
    (precondition_exp,) = self._environment.expression_manager.auto_promote(
        precondition
    )
    assert self._environment.type_checker.get_type(precondition_exp).is_bool_type()
    if precondition_exp == self._environment.expression_manager.TRUE():
        return
    free_vars = self._environment.free_vars_oracle.get_free_variables(
        precondition_exp
    )
    if len(free_vars) != 0:
        raise UPUnboundedVariablesError(
            f"The precondition {str(precondition_exp)} has unbounded variables:\n{str(free_vars)}"
        )
    if precondition_exp not in self._observing_preconditions:
        self._observing_preconditions.append(precondition_exp)



setattr(InstantaneousAction, 'add_agent', _instantaneous_add_agent)
setattr(InstantaneousAction, 'add_observing', add_observing)
setattr(InstantaneousAction, '__init__', __init_narrative_action_ext__)
setattr(InstantaneousAction, 'clear_actors', lambda self: self._consenting_actors.clear())
setattr(InstantaneousAction, 'actors', property(lambda self: self._consenting_actors))

from unified_planning.model.mixins.agents_set import (
    AgentsSetMixin,
    UPProblemDefinitionError,
    UPValueError,
    warn
)

def agents_set_add_agent(self, agent: "up.model.multi_agent.Agent"):
    """This method adds an Agent"""
    if agent not in self._agents:
        if self._has_name_method(agent.name):
            msg = f"The agent name {agent.name} is already used in the problem!  Different elements of a problem can have the same name if the environment flag error_used_name is disabled."
            if self._env.error_used_name or any(
                agent.name == a.name for a in self._agents
            ):
                raise UPProblemDefinitionError(msg)
            else:
                warn(msg)
        self._agents.append(agent)

def agent(self, name: str) -> "up.model.multi_agent.Agent":
        """Returns the agent with the given name."""
        for agent in self._agents:
            if agent._name == name:
                return agent
        raise UPValueError(f"Agent {name} is not defined!")

def has_agent(self, name: str) -> bool:
    """Returns True iff the agent 'name' is defined."""
    for agent in self._agents:
        if agent.name == name:
            return True
    return False

setattr(AgentsSetMixin, 'add_agent', agents_set_add_agent)
setattr(AgentsSetMixin, '_agents', list())
setattr(AgentsSetMixin, 'clear_agents', lambda self: self._agents.clear())
setattr(AgentsSetMixin, 'agents', property(lambda self: self._agents))
setattr(AgentsSetMixin, 'agent', agent)
setattr(AgentsSetMixin, 'has_agent', has_agent)

