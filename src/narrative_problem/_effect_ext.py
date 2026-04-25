from unified_planning.model.effect import (
    Effect, 
    EffectKind, 
    Iterable, 
    up,
    Set,
    Iterator,
    UPUnboundedVariablesError,
    Tuple
)

def __narrative_effect_ext_init__(
    self,
    fluent: "up.model.fnode.FNode",
    value: "up.model.fnode.FNode",
    condition: "up.model.fnode.FNode",
    kind: EffectKind = EffectKind.ASSIGN,
    forall: Iterable["up.model.variable.Variable"] = tuple(),
): 
    fve = fluent.environment.free_vars_extractor
    fluents_in_fluent = set(fve.get(fluent))
    fluents_in_fluent.remove(fluent)
    self._fluent = fluent
    self._value = value
    self._condition = condition
    self._kind = kind
    fvo = fluent.environment.free_vars_oracle
    free_vars: Set["up.model.variable.Variable"] = set(
        fvo.get_free_variables(fluent)
    )
    free_vars.update(fvo.get_free_variables(value))
    free_vars.update(fvo.get_free_variables(condition))

    def free_vars_without_duplicates() -> Iterator["up.model.variable.Variable"]:
        # store seen variables to avoid duplicates
        seen: Set["up.model.variable.Variable"] = set()
        for v in forall:
            if v in free_vars and v not in seen:
                seen.add(v)
                assert isinstance(
                    v, up.model.variable.Variable
                ), "Typing not respected"
                yield v
        unbounded_vars = free_vars.difference(seen)
        if unbounded_vars:
            raise UPUnboundedVariablesError(
                f"Some variables in the effect are unbounded: {unbounded_vars}"
            )

    self._forall = tuple(
        free_vars_without_duplicates()
    )
    assert (
        fluent.environment == value.environment
        and value.environment == condition.environment
        and all(fluent.environment == v.environment for v in self._forall)
    ), "Effect expressions have different environment."

setattr(Effect, '__init__', __narrative_effect_ext_init__)