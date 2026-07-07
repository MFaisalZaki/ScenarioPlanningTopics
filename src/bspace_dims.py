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
        
        # now we need to solver to find sequence of actions to update the status of the countries.
        self.formula.append(z3.And(map(z3.Or, self.countries_status.values())))
        
    def expr(self, model):
        ret_value = []
        ret_value_str = []
        for list1 in self.countries_status.values():
            for predicate in list1:
                predicate_value = model.evaluate(predicate, model_completion = True)
                if not predicate_value.py_value(): continue
                ret_value.append(predicate == predicate_value)
        # ret_value_str.append(str(ret_value[-1]))
        _status = z3.And(ret_value)
        self.var_domain.add(str(_status))
        return z3.And(ret_value)