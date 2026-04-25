import unified_planning as up
from unified_planning.model.mixins.fluents_set import (
    FluentsSetMixin,
    UPProblemDefinitionError,
    warn,
    Union
)

def add_fluents_narrative_ext(self,
    fluent_or_name: Union["up.model.fluent.Fluent", str],
    typename = None,
    *,
    default_initial_value = None,
    **kwargs: "up.model.types.Type",
) -> "up.model.fluent.Fluent":
    """Adds the given `fluent` to the `problem`.
    If the first parameter is not a `Fluent`, the parameters will be passed to the `Fluent` constructor to create it.

    :param fluent_or_name: `Fluent` instance or `name` of the `fluent` to be constructed.
    :param typename: If only the `name` of the `fluent` is given, this is the `fluent's type` (passed to the `Fluent` constructor).
    :param default_initial_value: If provided, defines the default value taken in initial state by
                                    a state variable of this `fluent` that has no explicit value.
    :param kwargs: If only the `name` of the `fluent` is given, these are the `fluent's parameters` (passed to the `Fluent` constructor).
    :return: The `fluent` passed or constructed.

    Example
    --------
    >>> from unified_planning.shortcuts import *
    >>> problem = Problem()
    >>> location = UserType("Location")
    >>> at_loc = Fluent("at_loc", BoolType(), l=location)  # creates a new fluent
    >>> problem.add_fluent(at_loc)  # adds it to the problem
    bool at_loc[l=Location]
    >>> problem.add_fluent("connected", BoolType(), l1=location, l2=location)  # creates a new fluent and add it to the problem.
    bool connected[l1=Location, l2=Location]
    >>>
    """
    if isinstance(fluent_or_name, up.model.fluent.Fluent):
        assert len(kwargs) == 0 and typename is None
        fluent = fluent_or_name
        assert (
            fluent.environment == self._env
        ), "Fluent does not have the same environment of the problem"
    else:
        fluent = up.model.fluent.Fluent(
            fluent_or_name, typename, None, environment=self.environment, **kwargs
        )
    if self._has_name_method(fluent.name):
        msg = f"Name {fluent.name} already defined! Different elements of a problem can have the same name if the environment flag error_used_name is disabled."
        if (self._env.error_used_name or any(
            fluent.name == f.name for f in self._fluents
        )) and (not any([name in fluent.name for name in ['intends', 'delegates', 'believes']])):
            raise UPProblemDefinitionError(msg)
        else:
            warn(msg)
    self._fluents.append(fluent)
    if not default_initial_value is None:
        (v_exp,) = self.environment.expression_manager.auto_promote(
            default_initial_value
        )
        self._fluents_defaults[fluent] = v_exp
    elif fluent.type in self._initial_defaults:
        self._fluents_defaults[fluent] = self._initial_defaults[fluent.type]
    if fluent.type.is_user_type():
        self._add_user_type_method(fluent.type)
    for param in fluent.signature:
        if param.type.is_user_type():
            self._add_user_type_method(param.type)

    return fluent

setattr(FluentsSetMixin, 'add_fluent', add_fluents_narrative_ext)