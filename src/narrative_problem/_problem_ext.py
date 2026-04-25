from unified_planning.model.problem import (
    Problem
)

def add_trigger(self, trigger) -> None:
    self._triggers.append(trigger)


setattr(Problem, 'add_trigger', add_trigger)
setattr(Problem, '_triggers', list())
