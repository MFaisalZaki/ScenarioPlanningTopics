from collections import defaultdict

import unified_planning as up
from unified_planning.model.problem import (
    Problem,
    UserTypesSetMixin,
    ObjectsSetMixin,
    FluentsSetMixin,
    InitialStateMixin,
    TimeModelMixin,
    MetricsMixin
)

def add_must_do_action(self, action) -> None:
    self._must_do_actions.append(action)

def clear_must_do_actions(self) -> None:
    self._must_do_actions.clear()

def add_utility(self, utility) -> None:
    self._characters_utility.append(utility)

def add_trigger(self, trigger) -> None:
    self._triggers.append(trigger)

def clear_triggers(self) -> None:
    self._triggers.clear()

def add_believe_trigger(self, actor, trigger) -> None:
    if actor not in self._believe_triggers:
        self._believe_triggers[actor] = set()
    self._believe_triggers[actor].add(trigger)

def clear_believe_triggers(self) -> None:
    self._believe_triggers.clear()

def add_believe_action(self, actor, action) -> None:
    if actor not in self._believe_actions:
        self._believe_actions[actor] = set()
    self._believe_actions[actor].add(action)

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
    new_p._believe_triggers = {actor: {a.clone() for a in triggers} for actor, triggers in self._believe_triggers.items()}
    new_p._believe_actions = {actor: {a.clone() for a in actions} for actor, actions in self._believe_actions.items()}
    new_p._characters_utility = [a.clone() for a in self._characters_utility]
    new_p._must_do_actions = [a.clone() for a in self._must_do_actions]

    # last as it requires actions to be cloned already
    MetricsMixin._clone_to(self, new_p, new_actions=new_p)
    return new_p

setattr(Problem, 'clone', clone)

_original_get_static_and_unused_fluents = Problem._get_static_and_unused_fluents

def _get_static_and_unused_fluents_narrative_ext(self):
    # Believe-actions and triggers are narrative-specific action collections
    # that the upstream pass doesn't know about. Without this, fluents only
    # written by believe-actions (e.g. mental-believes-*) get classified as
    # static and the grounder prunes any regular action that reads them.
    static_fluents, unused_fluents = _original_get_static_and_unused_fluents(self)
    fve = self._env.free_vars_extractor

    def _walk_instantaneous(a):
        for pre in a.preconditions:
            unused_fluents.difference_update(f.fluent() for f in fve.get(pre))
        for e in a.effects:
            unused_fluents.difference_update(f.fluent() for f in fve.get(e.fluent))
            unused_fluents.difference_update(f.fluent() for f in fve.get(e.value))
            unused_fluents.difference_update(f.fluent() for f in fve.get(e.condition))
            static_fluents.discard(e.fluent.fluent())

    for actions_set in self._believe_actions.values():
        for a in actions_set:
            if isinstance(a, up.model.action.InstantaneousAction):
                _walk_instantaneous(a)
    for triggers_set in self._believe_triggers.values():
        for t in triggers_set:
            if isinstance(t, up.model.action.InstantaneousAction):
                _walk_instantaneous(t)
    for t in self._triggers:
        if isinstance(t, up.model.action.InstantaneousAction):
            _walk_instantaneous(t)

    return static_fluents, unused_fluents

setattr(Problem, '_get_static_and_unused_fluents', _get_static_and_unused_fluents_narrative_ext)

setattr(Problem, '_must_do_actions', list())
setattr(Problem, 'add_must_do_action', add_must_do_action)
setattr(Problem, 'clear_must_do_actions', clear_must_do_actions)
setattr(Problem, 'must_do_actions', property(lambda self: self._must_do_actions))

setattr(Problem, '_triggers', list())
setattr(Problem, 'add_trigger', add_trigger)
setattr(Problem, 'clear_triggers', clear_triggers)
setattr(Problem, 'triggers', property(lambda self: self._triggers))

setattr(Problem, '_believe_triggers', defaultdict(set))
setattr(Problem, 'add_believe_trigger', add_believe_trigger)
setattr(Problem, 'clear_believe_triggers', clear_believe_triggers)
setattr(Problem, 'believe_triggers', property(lambda self: self._believe_triggers))


setattr(Problem, '_believe_actions', defaultdict(set))
setattr(Problem, 'add_believe_action', add_believe_action)
setattr(Problem, 'clear_believe_actions', clear_believe_actions)
setattr(Problem, 'believe_actions', property(lambda self: self._believe_actions))

setattr(Problem, '_characters_utility', list())
setattr(Problem, 'add_characters_utility', add_utility)
setattr(Problem, 'clear_characters_utility', lambda self: self._characters_utility.clear())
setattr(Problem, 'characters_utility', property(lambda self: self._characters_utility))