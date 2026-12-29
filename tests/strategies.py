"""What the properties are tested on: Hypothesis strategies for the topics.

changes     small changes to an instance: other opening facts, other stakes.
            `AS_SHIPPED` changes nothing.
tellings    walks through a topic from one of its instances: any sequence of
            actions that can happen, whatever the criteria say of it.
moves       one action of cameo in a drawn state it can happen in. Walking
            cameo takes over a second a step; this reaches further, faster.
"""

import json
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from itertools import combinations, permutations, product

from hypothesis import assume
from hypothesis import strategies as st
from unified_planning.engines import UPSequentialSimulator
from unified_planning.model import InstantaneousAction
from unified_planning.model.fluent import get_all_fluent_exp

from nrr_topics import TOPICS, FileSource, Instance


class World:
    """A problem to play on: which steps can happen, and what holds after."""

    def __init__(self, problem):
        self.problem = problem
        # some distances and numbers of a PDDL world are left undefined
        self.simulator = UPSequentialSimulator(
            self.problem, error_on_failed_checks=False
        )
        self.opening = State(self, self.simulator.get_initial_state())
        self._after = {}

    def names(self, type_name):
        """The names of the objects of a type."""
        return [o.name for o in self.problem.objects(self.problem.user_type(type_name))]

    def after(self, steps):
        """The state that `steps` lead to, and the steps that can follow. Walks
        share their beginnings, so each is worked out once."""
        if steps not in self._after:
            state = self.opening
            if steps:
                state = self.after(steps[:-1])[0].then(*steps[-1])
            can = self.simulator.get_applicable_actions(state.up)
            following = sorted(
                (a.name, *(str(p) for p in parameters)) for a, parameters in can
            )
            self._after[steps] = state, following
        return self._after[steps]


class State:
    """A state of a world, read by name: ``state("shed", "south_east")``."""

    def __init__(self, world, up):
        self.world, self.up = world, up

    def _objects(self, names):
        return [self.world.problem.object(n) for n in names]

    def __call__(self, fluent, *names):
        expression = self.world.problem.fluent(fluent)(*self._objects(names))
        return self.up.get_value(expression).constant_value()

    def can(self, action, *names):
        """Whether the action can happen here."""
        action = self.world.problem.action(action)
        return self.world.simulator.is_applicable(self.up, action, self._objects(names))

    def then(self, action, *names):
        """The state after the action."""
        action = self.world.problem.action(action)
        after = self.world.simulator.apply(self.up, action, self._objects(names))
        assert after is not None
        return State(self.world, after)

    def values(self):
        """The value of every ground fluent."""
        return {
            str(e): self.up.get_value(e).constant_value()
            for f in self.world.problem.fluents
            for e in get_all_fluent_exp(self.world.problem, f)
        }


@dataclass(repr=False)
class Move:
    """One step: the action, its arguments, and the states around it."""

    name: str
    args: tuple
    before: State
    after: State

    def __repr__(self):
        before, after = self.before.values(), self.after.values()
        facts = [
            f if v is True else f"{f} = {v}"
            for f, v in before.items()
            if v and "(" in f  # not the constants
        ]
        changed = {f: v for f, v in after.items() if v != before[f]}
        return f"{' '.join((self.name, *self.args))}\n  in {facts}\n  makes {changed}"


@lru_cache(maxsize=64)
def _world(instance_as_json):
    instance = Instance.from_dict(json.loads(instance_as_json))
    return World(TOPICS[instance.topic]().problem(instance)[0])


def world_of(instance):
    return _world(json.dumps(asdict(instance)))


# --- walks -------------------------------------------------------------------


@dataclass(repr=False)
class Telling:
    """A sequence of steps that can happen from an instance."""

    title: str
    world: World
    steps: tuple

    @property
    def following(self):
        """For each step, all those that could come next."""
        return [self.world.after(self.steps[: i + 1])[1] for i in range(len(self))]

    @property
    def moves(self):
        states = [self.world.after(self.steps[:i])[0] for i in range(len(self) + 1)]
        return [
            Move(s[0], s[1:], *around)
            for s, around in zip(self.steps, zip(states, states[1:]))
        ]

    def __len__(self):
        return len(self.steps)

    def __repr__(self):
        return f"{self.title}: {[' '.join(s) for s in self.steps]}"


def told(key, name, *steps):
    """A known telling, for one that is too rare to wait for: its steps, each
    ``"action arg ..."``, from the instance `name`."""
    instance = FileSource().instance(key, name)
    return Telling(
        instance.title, world_of(instance), tuple(tuple(s.split()) for s in steps)
    )


def instances(key, *names):
    """The shipped instances of a topic, or those named."""
    names = names or FileSource().names(key)
    return st.sampled_from(names).map(lambda n: FileSource().instance(key, n))


@st.composite
def tellings(draw, key, toward=(), among=None, length=12):
    """
    Draws an instance of a topic and walks through it.

    :param toward: The actions the property is about, or that lead to them: they
        are taken more often than the others.
    :param among: The instances to start from; those shipped by default.
    :param length: The most steps.
    """
    assert set(toward) <= {a.name for a in TOPICS[key]().domain().actions}
    instance = draw(instances(key) if among is None else among)
    world, steps = world_of(instance), ()
    # half of the walks go all the way; they shrink to one step
    lengths = [*range(1, length), *[length] * length]
    for _ in range(draw(st.sampled_from(lengths))):
        following = world.after(steps)[1]
        if not following:
            break
        wanted = [s for s in following if s[0] in toward]
        if wanted and draw(st.integers(0, 5)):
            following = wanted
        # the action first: some have many more arguments than others
        name = draw(st.sampled_from(sorted({s[0] for s in following})))
        steps += (draw(st.sampled_from([s for s in following if s[0] == name])),)
    return Telling(instance.title, world, steps)


# --- changed instances -------------------------------------------------------


@dataclass(frozen=True)
class Change:
    """Which facts and stakes of an instance to turn round, counted through all
    that it has and round again, so that a change fits any instance."""

    facts: tuple = ()
    stakes: tuple = ()
    usual: tuple = ()

    def of(self, instance):
        problem, _ = TOPICS[instance.topic]().problem(instance)
        written = {e.fluent.fluent() for a in problem.actions for e in a.effects}
        atoms = [
            f"({' '.join((f.name, *(str(a) for a in e.args)))})"
            for f in problem.fluents
            if f in written and f.type.is_bool_type()
            for e in get_all_fluent_exp(problem, f)
        ]
        turned = {atoms[n % len(atoms)] for n in self.facts}
        init = [fact for fact in instance.init if fact not in turned]
        init += sorted(turned - set(instance.init))
        rows = [list(row) for row in instance.preferences]
        for n in {n % len(rows) for n in self.stakes}:
            rows[n][2] = OTHER_WAY[rows[n][2]]
        usual = dict(instance.conventional)
        for driver in {list(usual)[n % len(usual)] for n in self.usual}:
            if isinstance(usual[driver], bool):
                usual[driver] = not usual[driver]
        return replace(instance, init=init, preferences=rows, conventional=usual)


OTHER_WAY = {True: False, False: True, "up": "down", "down": "up"}
AS_SHIPPED = Change()


def changes():
    """Draws a change of a few facts, stakes and drivers."""

    def few(most):
        return st.lists(st.integers(0, 999), max_size=most, unique=True).map(tuple)

    return st.builds(Change, facts=few(3), stakes=few(2), usual=few(1))


# --- cameo -------------------------------------------------------------------

RUNGS = ("neutral", "tense", "hostile", "in-conflict")
BOTH_WAYS = ("partners", "talks", "allied", "truce", "detente", "fresh-alliance")
COUNTRIES = ("aterra", "borel", "cyra")
CAST = Instance(
    topic="cameo",
    objects={
        "country": list(COUNTRIES),
        "group": [f"{c}-pop" for c in COUNTRIES],
        "body": ["council-of-nations", "tribunal", "relief-corps"],
    },
    init=[f"(population-of {c}-pop {c})" for c in COUNTRIES],
    actors=list(COUNTRIES),
)


@lru_cache(maxsize=None)
def cast():
    """The world of `CAST`, where a state may have any traits. The simulator
    takes a fact that no action writes to be as the instance has it for good, so
    here an action that is never told writes the traits."""
    problem, _ = TOPICS["cameo"]().problem(CAST)
    traits = InstantaneousAction("traits")
    for fluent in problem.get_static_fluents():
        if fluent.type.is_bool_type() and fluent.name != "population-of":
            traits.add_effect(next(get_all_fluent_exp(problem, fluent)), True)
    schemas = tuple(sorted(a.name for a in problem.actions))
    problem.add_action(traits)
    return World(problem), schemas


@lru_cache(maxsize=None)
def _bindings(schema):
    """The arguments of an action of cameo: different countries, and a people
    that is the one its country has."""
    world, _ = cast()
    action = world.problem.action(schema)
    pools = [world.names(p.type.name) for p in action.parameters]
    owned = []  # a people and its country, as positions
    for p in _conjuncts(action):
        if p.is_fluent_exp() and p.fluent().name == "population-of":
            owned.append([action.parameters.index(a.parameter()) for a in p.args])
    return [
        names
        for names in product(*pools)
        if len(set(names)) == len(names)
        and all(names[p] == f"{names[g]}-pop" for p, g in owned)
    ]


@lru_cache(maxsize=None)
def _loose_facts():
    """Every fact of a state but the rungs and whose people are whose."""
    problem = cast()[0].problem
    return [
        (f.name, *(str(a) for a in e.args))
        for f in problem.fluents
        if f.type.is_bool_type() and f.name not in (*RUNGS, "population-of")
        for e in get_all_fluent_exp(problem, f)
        if len({str(a) for a in e.args}) == len(e.args)
    ]


def _conjuncts(action):
    for p in action.preconditions:
        yield from p.args if p.is_and() else (p,)


class _Facts(dict):
    """The facts of a state of cameo. A pair of countries has one rung, and a tie
    that holds both ways is written both ways."""

    def put(self, name, args, value=True):
        ways = [args]
        if name in RUNGS + BOTH_WAYS:
            ways.append(args[::-1])
        for way in ways:
            if name in RUNGS and value:
                self.update({(rung, *way): False for rung in RUNGS})
            self[(name, *way)] = value


@st.composite
def moves(draw, *schemas, facts_between=()):
    """
    Draws a state of three countries and one of the actions `schemas`, all by
    default, that can happen in it.

    A state is any: a rung for each pair, an economy for each country and a dozen
    other facts, more of them about who the action is between. What the action
    needs is then made so, one way of it where there are several.

    :param facts_between: Facts that hold from the first country of the action to
        the second, unless the action needs them not to.
    """
    world, every = cast()
    problem = world.problem
    assert set(schemas) <= set(every)
    schema = draw(st.sampled_from(schemas or every))
    args = draw(st.sampled_from(_bindings(schema)))
    facts = _Facts()
    for pair in combinations(COUNTRIES, 2):
        facts.put(draw(st.sampled_from(RUNGS)), pair)
    close = [fact for fact in _loose_facts() if set(fact[1:]) <= {*args}]
    for pool, most in ((close, 8), (_loose_facts(), 6)):
        for name, *names in draw(
            st.lists(st.sampled_from(pool), max_size=most, unique=True)
        ):
            facts.put(name, tuple(names))
    if {*args[:2]} <= {*COUNTRIES} and len(args) > 1:
        for name in facts_between:
            facts.put(name, args[:2])
    action = problem.action(schema)
    binding = dict(zip((p.name for p in action.parameters), args))

    def make(condition, value=True):
        """Makes a condition so; one on numbers or on every object is left to
        chance. `binding` says who a parameter or a variable stands for."""
        if condition.is_not():
            make(condition.arg(0), not value)
        elif condition.is_and() if value else condition.is_or():
            for part in condition.args:
                make(part, value)
        elif condition.is_and() or condition.is_or():
            make(draw(st.sampled_from(condition.args)), value)
        elif condition.is_exists() and value:
            for variable in condition.variables():
                names = world.names(variable.type.name)
                binding[str(variable.name)] = draw(st.sampled_from(names))
            make(condition.arg(0))
        elif condition.is_fluent_exp() and condition.fluent().type.is_bool_type():
            name = condition.fluent().name
            names = tuple(binding[str(a)] for a in condition.args)
            if name != "population-of":
                facts.put(name, names, value)

    for condition in action.preconditions:
        make(condition)
    # a rung that was to be off may have been the only one
    for pair in permutations(COUNTRIES, 2):
        if not any(facts[(rung, *pair)] for rung in RUNGS):
            facts.put(draw(st.sampled_from(RUNGS)), pair)
    promote = problem.environment.expression_manager.auto_promote
    values = {}
    for (name, *names), value in facts.items():
        fluent = problem.fluent(name)(*[problem.object(n) for n in names])
        (values[fluent],) = promote(value)
    for country in COUNTRIES:
        fluent = problem.fluent("economy")(problem.object(country))
        (values[fluent],) = promote(draw(st.integers(-1, 10)))
    before = State(world, world.opening.up.make_child(values))
    assume(before.can(schema, *args))
    return Move(schema, args, before, before.then(schema, *args))
