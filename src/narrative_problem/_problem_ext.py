from unified_planning.model.problem import (
    Problem,
    UserTypesSetMixin,
    ObjectsSetMixin,
    FluentsSetMixin,
    InitialStateMixin,
    TimeModelMixin,
    MetricsMixin
)

def add_utility(self, utility) -> None:
    self._characters_utility.append(utility)

def add_trigger(self, trigger) -> None:
    self._triggers.append(trigger)

def clear_triggers(self) -> None:
    self._triggers.clear()

def add_believe_action(self, action) -> None:
    self._believe_actions.append(action)

def clear_believe_actions(self) -> None:
    self._believe_actions.clear()

def clone(self):
    new_p = Problem(self._name, self._env)
    UserTypesSetMixin._clone_to(self, new_p)
    ObjectsSetMixin._clone_to(self, new_p)
    FluentsSetMixin._clone_to(self, new_p)
    InitialStateMixin._clone_to(self, new_p)
    TimeModelMixin._clone_to(self, new_p)

    new_p._actions = [a.clone() for a in self._actions]
    new_p._events = [a.clone() for a in self._events]
    new_p._processes = [a.clone() for a in self._processes]
    new_p._timed_effects = {
        t: [e.clone() for e in el] for t, el in self._timed_effects.items()
    }
    new_p._timed_goals = {i: [g for g in gl] for i, gl in self._timed_goals.items()}
    new_p._goals = self._goals[:]
    new_p._trajectory_constraints = self._trajectory_constraints[:]
    new_p._fluents_assigned = {
        t: d.copy() for t, d in self._fluents_assigned.items()
    }
    new_p._triggers = [a.clone() for a in self._triggers]
    new_p._believe_actions = [a.clone() for a in self._believe_actions]
    new_p._characters_utility = [a.clone() for a in self._characters_utility]

    # last as it requires actions to be cloned already
    MetricsMixin._clone_to(self, new_p, new_actions=new_p)
    return new_p

setattr(Problem, 'clone', clone)

setattr(Problem, '_triggers', list())
setattr(Problem, 'add_trigger', add_trigger)
setattr(Problem, 'clear_triggers', clear_triggers)
setattr(Problem, 'triggers', property(lambda self: self._triggers))

setattr(Problem, '_believe_actions', list())
setattr(Problem, 'add_believe_action', add_believe_action)
setattr(Problem, 'clear_believe_actions', clear_believe_actions)
setattr(Problem, 'believe_actions', property(lambda self: self._believe_actions))

setattr(Problem, '_characters_utility', list())
setattr(Problem, 'add_characters_utility', add_utility)
setattr(Problem, 'clear_characters_utility', lambda self: self._characters_utility.clear())
setattr(Problem, 'characters_utility', property(lambda self: self._characters_utility))