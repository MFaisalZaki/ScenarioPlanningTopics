import z3
from collections import defaultdict
from itertools import combinations
from behaviour_planning_smt.bss.features.base import DimensionConstructorSMT
from pypmt.encoders.utilities import str_repr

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


class DominatedMoves(DimensionConstructorSMT):
    """Plausibility as a behaviour dimension: the number of plan steps whose
    fired action is myopically dominated — a strictly better-paying action of
    the same owner was applicable in the same state. 0 means every move was
    greedy; higher counts are increasingly implausible futures. The FBI loop
    then diversifies over plausibility itself, so miscalculation futures are
    generated deliberately and labelled by construction.

    This is the sequential approximation of rationality (only the acting
    agent is judged per step, no synchronous idle discipline); the ABM R2
    check in plausibility.py remains the exact game-theoretic verdict.

    additional_information:
      lifted_names: lifted action names, for parsing grounded action keys
      env_actions:  lifted names owned by the environment (never dominated)
      payoff:       callable(grounded_action, owner, lifted_name) -> number;
                    the owner is the action's first parameter
    """

    def __init__(self, task, additional_information):
        super().__init__('dominated-moves', task, additional_information)

    def __parse__(self, key):
        # grounded keys are '<lifted>_<obj>_<obj>...'; match the longest
        # lifted name first so 'mediate-conflict' wins over 'mediate'
        for name in sorted(self.addinfo['lifted_names'], key=len, reverse=True):
            if key.startswith(name + '_'):
                return name, key[len(name) + 1:].split('_')
        raise ValueError(f'cannot parse grounded action key: {key}')

    def __literal__(self, node, t, encoder):
        # precondition FNode -> z3 at step t; None marks a fluent the
        # reachability grounder pruned (statically false)
        if node.is_not():
            inner = self.__literal__(node.arg(0), t, encoder)
            return None if inner is None else z3.Not(inner)
        if node.is_and():
            inner = [self.__literal__(a, t, encoder) for a in node.args]
            return None if any(i is None for i in inner) else z3.And(inner)
        steps = encoder.up_fluent_to_z3.get(str_repr(node))
        return None if steps is None else steps[t]

    def __applicable__(self, action, t, encoder):
        literals = []
        for pre in action.preconditions:
            lit = self.__literal__(pre, t, encoder)
            if lit is None:
                return None
            literals.append(lit)
        return z3.And(literals) if literals else z3.BoolVal(True, ctx=encoder.ctx)

    def __encode__(self, encoder):
        env = set(self.addinfo.get('env_actions', []))
        payoff = self.addinfo['payoff']
        ctx = encoder.ctx

        info = {}  # grounded key -> (owner, payoff, grounded action)
        for action in self.task.actions:
            key = str_repr(action)
            if key not in encoder.up_actions_to_z3:
                continue
            lifted, params = self.__parse__(key)
            if lifted in env:
                continue
            info[key] = (params[0], payoff(action, params[0], lifted), action)

        better = {key: [b for b, (o2, u2, _) in info.items()
                        if b != key and o2 == owner and u2 > u]
                  for key, (owner, u, _) in info.items()}

        # actions at step t read the state at t; the final state has no
        # outgoing step
        steps = len(next(iter(encoder.up_fluent_to_z3.values()))) - 1
        step_flags = []
        for t in range(steps):
            fired_dominated = []
            for key, (owner, u, action) in info.items():
                alternatives = []
                for alt in better[key]:
                    applicable = self.__applicable__(info[alt][2], t, encoder)
                    if applicable is not None:
                        alternatives.append(applicable)
                if alternatives:
                    fired_dominated.append(z3.And(encoder.up_actions_to_z3[key][t],
                                                  z3.Or(alternatives)))
            flag = z3.Bool(f'dominated_step_{t}', ctx=ctx)
            self.formula.append(flag == (z3.Or(fired_dominated) if fired_dominated
                                         else z3.BoolVal(False, ctx=ctx)))
            step_flags.append(flag)

        self.count = z3.Int('dominated_moves', ctx=ctx)
        one, zero = z3.IntVal(1, ctx=ctx), z3.IntVal(0, ctx=ctx)
        self.formula.append(self.count == z3.Sum([z3.If(f, one, zero) for f in step_flags]))

    def expr(self, model):
        value = model.evaluate(self.count, model_completion=True)
        self.var_domain.add(str(value))
        return self.count == value


def dominated_moves_value(behaviour_expr):
    """The integer value in a DominatedMoves behaviour expression
    (z3 may order the equality either way round)."""
    a0, a1 = behaviour_expr.arg(0), behaviour_expr.arg(1)
    return (a0 if z3.is_int_value(a0) else a1).as_long()