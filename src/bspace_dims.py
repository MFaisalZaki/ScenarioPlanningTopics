import z3
from collections import defaultdict
from itertools import combinations
from behaviour_planning_smt.bss.features.base import DimensionConstructorSMT

class StatesStatus(DimensionConstructorSMT):
    
    def __init__(self, task, additional_information):
        super().__init__('states-status', task, additional_information)

    def __encode__(self, encoder):
        self.countries_status = defaultdict(list)
        for country_a, country_b in combinations(filter(lambda e: e.type.name == 'country', self.task.all_objects), 2):
            for state_status in self.addinfo['fluents']:
                flst = encoder.up_fluent_to_z3.get(f'{state_status}_{country_a.name}_{country_b.name}', None)
                assert flst is not None, f'Fluent {state_status}_{country_a.name}_{country_b.name} not found in the task.'
                self.countries_status[(country_a.name, country_b.name)].append(flst[-1])
        
        # Require at least one tracked dyad to leave neutral by the horizon
        # (Or over all statuses, NOT And-per-dyad: forcing every dyad
        # non-neutral makes deep escalation like in-conflict unreachable
        # within short horizons). The all-neutral do-nothing future must stay
        # excluded: it is witnessed by the empty plan, which
        # BehaviourSpaceSMT.check returns as None and the FBI loop reads as
        # an exhausted behaviour space.
        all_statuses = [p for preds in self.countries_status.values() for p in preds]
        self.formula.append(z3.Or(all_statuses))

    def expr(self, model):
        # The behaviour is the complete final status vector (false literals
        # included): all-neutral is its own behaviour class and forbidding a
        # behaviour excludes exactly that vector.
        ret_value = []
        for list1 in self.countries_status.values():
            for predicate in list1:
                predicate_value = model.evaluate(predicate, model_completion = True)
                ret_value.append(predicate == predicate_value)
        _status = z3.And(ret_value)
        self.var_domain.add(str(_status))
        return _status