import z3
from collections import defaultdict
from itertools import combinations
from behaviour_planning_smt.bss.features.base import DimensionConstructorSMT
from pypmt.encoders.utilities import str_repr

# the escalation ladder, least to most severe; delta strata compare final
# dyad levels against initial ones along this order
SEVERITY = ['cooperative', 'neutral', 'tense', 'hostile', 'in-conflict']


class StatesStatus(DimensionConstructorSMT):
    
    def __init__(self, task, additional_information):
        super().__init__('states-status', task, additional_information)

    def __encode__(self, encoder):
        self.countries_status = defaultdict(list)
        for country_a, country_b in combinations(filter(lambda e: e.type.name == 'country', self.task.all_objects), 2):
            for state_status in self.addinfo['fluents']:
                flst = encoder.up_fluent_to_z3.get(f'{state_status}_{country_a.name}_{country_b.name}', None)
                if flst is None:
                    # statically unreachable for this dyad (trait-gated
                    # actions let the reachability grounder prune it):
                    # constant false, contributes no diversity
                    continue
                self.countries_status[(country_a.name, country_b.name)].append(flst[-1])
        assert self.countries_status, 'no tracked status fluent was grounded - check the dimension fluent names'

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


class ScenarioShape(DimensionConstructorSMT):
    """Constraint-only pseudo-dimension shaping the generated futures. Its
    expr() returns None, so it never contributes to the behaviour signature —
    it only prunes which trajectories are admissible:

      full_horizon:     every actionable step must fire an action. The
                        encoder already denies gaps (an action at t needs an
                        action at t-1), so forcing the last actionable step
                        fills the whole horizon and kills 1-event futures.
      no_vacuous_steps: a fired action must change the state — at least one
                        add effect currently false or delete effect
                        currently true. Kills filler like re-protesting an
                        already protesting population.
      require:          relation predicates that must hold for some tracked
                        dyad in the final state (e.g. ['in-conflict']).
      forbid:           relation predicates no tracked dyad may show in the
                        final state. require/forbid together stratify
                        generation by escalation severity, with disjoint
                        strata across separate planner runs.
      delta:            None or 'new-war' | 'escalation' | 'resolution' |
                        'frozen' — strata defined RELATIVE to the initial
                        state, for problems grounded in a non-neutral world
                        (absolute strata are vacuous there: an inherited war
                        satisfies 'some dyad in-conflict' with zero war
                        events). With W = some dyad newly at war, A = some
                        dyad strictly above its initial severity, R = some
                        initially-warring dyad now below in-conflict:
                          new-war    = W
                          escalation = A and not W   (W implies A)
                          resolution = not A and R
                          frozen     = not A and not R
                        These partition the final-state space, so the union
                        of per-stratum runs stays behaviour-diverse exactly
                        as with absolute strata.
      justified:        None, 'outcome' or 'signature' — causal-chain
                        justification: every fired action must leave a mark,
                        either an add effect it actually flipped that is
                        read by a later fired action while still true (a
                        causal link), or an effect whose flip persists to
                        the final state (a lasting mark). Because ALL fired
                        actions carry the constraint, causal links compose
                        into chains that are well-founded (time strictly
                        increases) and terminate in the final state — no
                        recursion needed. 'outcome' accepts a lasting mark
                        on any fluent; 'signature' only on the tracked
                        relation predicates (signature_fluents), forcing
                        every chain to end in the behaviour vector itself.
                        Kills effects overwritten unread (talks opened then
                        cut, unconsumed enablers); read-links are positive
                        preconditions only, matching the STRIPS domain.
      signature_fluents: relation predicates anchoring 'signature' mode.
    """

    def __init__(self, task, additional_information):
        super().__init__('scenario-shape', task, additional_information)

    def __dyad_finals__(self, encoder, predicate):
        for a, b in combinations(filter(lambda e: e.type.name == 'country', self.task.all_objects), 2):
            flst = encoder.up_fluent_to_z3.get(f'{predicate}_{a.name}_{b.name}', None)
            if flst is not None:
                yield flst[-1]

    def __encode__(self, encoder):
        ctx = encoder.ctx
        action_steps = len(next(iter(encoder.up_actions_to_z3.values())))

        if self.addinfo.get('full_horizon', True):
            # the encoder disables the very last step and denies gaps, so an
            # action at the last actionable step chains back to step 0
            last = [steps[action_steps - 2] for steps in encoder.up_actions_to_z3.values()]
            self.formula.append(z3.Or(last))

        if self.addinfo.get('no_vacuous_steps', True):
            for action in self.task.actions:
                key = str_repr(action)
                if key not in encoder.up_actions_to_z3:
                    continue
                # numeric effects (increase/decrease by a nonzero constant)
                # always change the state — the action is never vacuous
                if any(not (eff.value.is_true() or eff.value.is_false())
                       for eff in action.effects):
                    continue
                for t in range(action_steps - 1):
                    changes = []
                    for eff in action.effects:
                        steps = encoder.up_fluent_to_z3.get(str_repr(eff.fluent))
                        if steps is None:
                            continue  # pruned fluent: touching it changes nothing
                        if eff.value.is_true():
                            changes.append(z3.Not(steps[t]))
                        elif eff.value.is_false():
                            changes.append(steps[t])
                    self.formula.append(z3.Implies(encoder.up_actions_to_z3[key][t],
                                                   z3.Or(changes) if changes
                                                   else z3.BoolVal(False, ctx=ctx)))

        for predicate in self.addinfo.get('require', []):
            finals = list(self.__dyad_finals__(encoder, predicate))
            assert finals, f'required predicate {predicate} is grounded for no dyad - stratum unreachable'
            self.formula.append(z3.Or(finals))
        for predicate in self.addinfo.get('forbid', []):
            for final in self.__dyad_finals__(encoder, predicate):
                self.formula.append(z3.Not(final))

        if self.addinfo.get('delta'):
            self.__encode_delta__(encoder, self.addinfo['delta'])

        mode = self.addinfo.get('justified')
        if mode:
            assert mode in ('outcome', 'signature'), f'unknown justification mode: {mode}'
            self.__encode_justification__(encoder, mode, action_steps)

    def __encode_delta__(self, encoder, mode):
        ctx = encoder.ctx
        # initial dyad levels, read off the task (the encoder pins t=0 to
        # these anyway); str_repr keys match encoder.up_fluent_to_z3
        init = {str_repr(f): v for f, v in self.task.initial_values.items()}

        def final(level, a, b):
            steps = encoder.up_fluent_to_z3.get(f'{level}_{a}_{b}')
            return None if steps is None else steps[-1]

        rose, new_wars, resolved = [], [], []
        for ca, cb in combinations(filter(lambda e: e.type.name == 'country', self.task.all_objects), 2):
            a, b = ca.name, cb.name
            level0 = next((i for i, lvl in enumerate(SEVERITY)
                           if (v := init.get(f'{lvl}_{a}_{b}')) is not None and v.is_true()),
                          SEVERITY.index('neutral'))
            for lvl in SEVERITY[level0 + 1:]:
                f = final(lvl, a, b)
                if f is not None:
                    rose.append(f)
            war = final('in-conflict', a, b)
            if war is not None:
                if level0 < len(SEVERITY) - 1:
                    new_wars.append(war)
                else:
                    resolved.append(z3.Not(war))

        false = z3.BoolVal(False, ctx=ctx)
        strata = {
            'new-war':    z3.Or(new_wars) if new_wars else false,
            'escalation': z3.And(z3.Not(z3.Or(new_wars)) if new_wars else z3.BoolVal(True, ctx=ctx),
                                 z3.Or(rose) if rose else false),
            'resolution': z3.And(z3.Not(z3.Or(rose)) if rose else z3.BoolVal(True, ctx=ctx),
                                 z3.Or(resolved) if resolved else false),
            'frozen':     z3.And(z3.Not(z3.Or(rose)) if rose else z3.BoolVal(True, ctx=ctx),
                                 z3.Not(z3.Or(resolved)) if resolved else z3.BoolVal(True, ctx=ctx)),
        }
        assert mode in strata, f'unknown delta stratum: {mode}'
        self.formula.append(strata[mode])

    def __atoms__(self, node):
        # positive fluent atoms of a precondition; negations only guard
        # equality in this domain, so they carry no causal reads
        if node.is_and():
            for arg in node.args:
                yield from self.__atoms__(arg)
        elif node.is_fluent_exp():
            yield node

    def __encode_justification__(self, encoder, mode, action_steps):
        ctx = encoder.ctx
        if mode == 'outcome':
            anchored = lambda key: True
        else:
            sig = self.addinfo.get('signature_fluents', [])
            assert sig, "justified='signature' needs signature_fluents"
            anchored = lambda key: any(key.startswith(p + '_') for p in sig)

        actions = {}   # grounded key -> action
        readers = defaultdict(list)   # fluent key -> action keys reading it
        for action in self.task.actions:
            key = str_repr(action)
            if key not in encoder.up_actions_to_z3:
                continue
            actions[key] = action
            for pre in action.preconditions:
                for atom in self.__atoms__(pre):
                    readers[str_repr(atom)].append(key)

        final = action_steps - 1        # fluents' last index
        last_actionable = action_steps - 2
        for key, action in actions.items():
            # in outcome mode a numeric effect is itself a lasting mark: the
            # deltas are nonzero constants, so the final value shifts (exact
            # cancellation would need an offsetting later increase — an
            # accepted approximation)
            if mode == 'outcome' and any(not (eff.value.is_true() or eff.value.is_false())
                                         for eff in action.effects):
                continue
            for t in range(action_steps - 1):
                marks = []
                for eff in action.effects:
                    fkey = str_repr(eff.fluent)
                    steps = encoder.up_fluent_to_z3.get(fkey)
                    if steps is None:
                        continue  # pruned fluent: flipping it leaves no mark
                    if eff.value.is_true():
                        # the add actually flipped f, and f is either read
                        # while still true or survives to the final state
                        uses, chain = [], []
                        for t2 in range(t + 1, final + 1):
                            chain.append(steps[t2])
                            if t2 <= last_actionable and readers.get(fkey):
                                fired = [encoder.up_actions_to_z3[b][t2] for b in readers[fkey]]
                                uses.append(z3.And(z3.And(chain), z3.Or(fired)))
                        if anchored(fkey):
                            uses.append(z3.And(chain))
                        if uses:
                            marks.append(z3.And(z3.Not(steps[t]), z3.Or(uses)))
                    elif eff.value.is_false() and anchored(fkey):
                        # the delete actually flipped f and the removal lasts
                        gone = [z3.Not(steps[t2]) for t2 in range(t + 1, final + 1)]
                        marks.append(z3.And(steps[t], z3.And(gone)))
                self.formula.append(z3.Implies(encoder.up_actions_to_z3[key][t],
                                               z3.Or(marks) if marks
                                               else z3.BoolVal(False, ctx=ctx)))

    def expr(self, model):
        return None


class EventArcs(DimensionConstructorSMT):
    """Path-aware diversity: the behaviour signature additionally records,
    per tracked event group, whether such an event EVER fired. Final-state
    diversity alone lets two futures reach the same (or a merely
    vector-distinct) end through the identical story — with this dimension,
    futures that differ in their decisive events (who invaded whom, how a
    domestic crisis resolved) are distinct behaviour classes, so the
    portfolio is diverse as *stories*, not only as end-states.

    additional_information:
      track: list of [lifted_action_name, param_indices] — grounded actions
             of that lifted name are grouped by the projection of their
             parameters onto param_indices (e.g. ['attack', [0, 1]] groups
             by attacker/target, ignoring the population argument); the
             signature holds one ever-fired boolean per group.

    Combining dimensions refines classes, so cross-stratum disjointness is
    preserved. The trade-off: at small per-stratum k, two returned futures
    may now share a final state while differing in arcs.
    """

    def __init__(self, task, additional_information):
        super().__init__('event-arcs', task, additional_information)

    def __encode__(self, encoder):
        ctx = encoder.ctx
        tracked = {name: idxs for name, idxs in self.addinfo['track']}
        # longest name first so 'mediate-conflict' wins over 'mediate'
        lifted = sorted(tracked, key=len, reverse=True)

        groups = defaultdict(list)   # (lifted, projected params) -> step vars
        for key, avars in encoder.up_actions_to_z3.items():
            for name in lifted:
                if key.startswith(name + '_'):
                    params = key[len(name) + 1:].split('_')
                    proj = tuple(params[i] for i in tracked[name])
                    groups[(name, proj)].append(avars)
                    break

        self.arcs = {}
        for (name, proj), members in sorted(groups.items()):
            fireable = len(members[0]) - 1   # the encoder disables the last step
            fired = [v[t] for v in members for t in range(fireable)]
            flag = z3.Bool(f'arc_{name}_{"_".join(proj)}', ctx=ctx)
            self.formula.append(flag == z3.Or(fired))
            self.arcs[(name, proj)] = flag
        assert self.arcs, 'no tracked action was grounded - check track names'

    def expr(self, model):
        # the complete arc valuation, false literals included: forbidding a
        # behaviour excludes exactly one (final state x arcs) configuration
        ret_value = [flag == model.evaluate(flag, model_completion=True)
                     for flag in self.arcs.values()]
        _arcs = z3.And(ret_value)
        self.var_domain.add(str(_arcs))
        return _arcs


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