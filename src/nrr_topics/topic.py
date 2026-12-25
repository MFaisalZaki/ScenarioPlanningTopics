"""
A topic: one world, as a scenario planning problem for polyscene. A
`RiskTopic` is a risk of the National Risk Register, its domain built with the
unified_planning API; a `PddlTopic` reads its domain from a PDDL file.

A topic has two halves:

    domain      what CAN happen: types, fluents and actions, built with the
                unified_planning API or read from PDDL. Fixed per topic. It
                also says which
                action schemas are happenings (the world's own moves, which
                no actor performs).
    instance    what IS the case: the objects, the opening facts and the
                actors' stakes (preferences, concerns, the conventional
                outcome, the budget). Varies per run, and comes from a
                source (`nrr_topics.sources`): a hand-written file now,
                news coverage later.

`topic.problem(instance)` joins them into what every polyscene backend
takes: a unified_planning `Problem` and its `Criteria`.
"""

import json
import re
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

from polyscene.criteria import Criteria
from unified_planning.exceptions import UPUsageError
from unified_planning.io import PDDLReader
from unified_planning.model import Fluent, FNode, InstantaneousAction, Object, Problem
from unified_planning.shortcuts import BoolType, UserType

NUMERIC_FACT = re.compile(r"\(\s*=\s*(\([^()]*\))\s*(-?\d+(?:\.\d+)?)\s*\)")
"""A numeric opening fact, ``(= (breath marta) 3)``."""

Effect = Union[Tuple[FNode, bool], Tuple[FNode, bool, FNode]]
"""A fluent expression and its new value, and optionally the condition under
which the effect fires."""


@dataclass(frozen=True)
class Instance:
    """
    One situation a topic is run on. The fields are those a news pipeline
    fills: who and what is involved (`objects`), what holds now (`init`), and
    what each actor wants (`preferences`), beside the analyst's framing
    (`concerns`, `conventional`, `budget`).

    A fact or fluent is written as its PDDL atom: ``"(service_up water_co)"``.

    :param topic: The key of the topic this instance is for.
    :param objects: Per type of the domain, the names of its objects.
    :param init: The facts true at the start; every other boolean is false. A
        numeric fluent starts at zero, or at what ``"(= (breath marta) 3)"`` says.
    :param actors: The objects that act for themselves.
    :param preferences: Rows ``[actor, fluent, value, weight]`` (see
        `polyscene.criteria.Criteria`).
    :param concerns: Fluents a scenario is relevant for changing.
    :param conventional: The expected end value of each driver; a scenario
        is challenging when one ends otherwise.
    :param budget: The most actions a scenario may hold.
    :param source: Where the instance came from: ``{"kind": "hand-written"}``
        now; a news source records its query and articles here.
    :param title: A one-line description.
    """

    topic: str
    objects: Dict[str, List[str]]
    init: List[str]
    actors: List[str]
    preferences: List[List[Any]] = field(default_factory=list)
    concerns: List[str] = field(default_factory=list)
    conventional: Dict[str, Any] = field(default_factory=dict)
    budget: int = 4
    source: Dict[str, Any] = field(default_factory=dict)
    title: str = ""

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> "Instance":
        unknown = set(raw) - set(cls.__dataclass_fields__)
        if unknown:
            raise UPUsageError(f"unknown instance fields {sorted(unknown)}")
        return cls(**raw)

    @classmethod
    def from_json(cls, path: str) -> "Instance":
        with open(path) as f:
            return cls.from_dict(json.load(f))


class Topic:
    """
    The base of every topic. A subclass sets the class attributes and builds
    its domain in `build`, with the helpers `fluent` and `action`.
    """

    #: the topic's key, as instances name it
    key: str = ""
    #: the topic's name; for a risk, its name in the register
    title: str = ""
    #: the action schemas no actor performs
    happenings: Tuple[str, ...] = ()
    #: where a schema names its actor and target, when not (0, 1)
    principals: Dict[str, Tuple[int, Optional[int]]] = {}

    def __init__(self) -> None:
        self._problem: Optional[Problem] = None

    # --- the domain ----------------------------------------------------------

    def build(self, problem: Problem) -> None:
        """Adds the topic's types, fluents and actions to `problem`."""
        raise NotImplementedError

    def domain(self) -> Problem:
        """The domain alone: a problem with no objects and no opening facts."""
        problem = Problem(self.key)
        self._problem = problem
        self.types: Dict[str, Any] = {}
        self.build(problem)
        return problem

    def type(self, name: str) -> Any:
        """The user type `name`, made once."""
        if name not in self.types:
            self.types[name] = UserType(name)
        return self.types[name]

    def fluent(self, name: str, **params: Any) -> Fluent:
        """A boolean fluent, false unless the instance says otherwise."""
        assert self._problem is not None
        f = Fluent(name, BoolType(), **params)
        self._problem.add_fluent(f, default_initial_value=False)
        return f

    def action(
        self,
        name: str,
        params: Dict[str, Any],
        pre: Callable[..., Sequence[FNode]] = lambda **p: (),
        eff: Callable[..., Sequence[Effect]] = lambda **p: (),
    ) -> InstantaneousAction:
        """An action. `pre` and `eff` are called with the action's parameters
        by name: `pre` returns its preconditions, `eff` pairs of a fluent
        expression and its new value, or triples with the effect's condition.

            self.action("repair", {"c": company, "p": place},
                        pre=lambda c, p: [Not(supply_ok(p))],
                        eff=lambda c, p: [(supply_ok(p), True)])
        """
        assert self._problem is not None
        a = InstantaneousAction(name, **params)
        args = {n: a.parameter(n) for n in params}
        for condition in pre(**args):
            a.add_precondition(condition)
        for fluent_exp, value, *condition in eff(**args):
            a.add_effect(fluent_exp, value, *condition)
        self._problem.add_action(a)
        return a

    # --- an instance ----------------------------------------------------------

    def problem(self, instance: Instance) -> Tuple[Problem, Criteria]:
        """The problem and criteria of `instance`, for any polyscene backend."""
        if instance.topic != self.key:
            raise UPUsageError(f"instance is for {instance.topic!r}, not {self.key!r}")
        problem = self.domain()
        problem.name = f"{self.key}-{instance.title or 'instance'}"
        problem.name = re.sub(r"[^A-Za-z0-9_-]+", "-", problem.name).strip("-").lower()
        for type_name, names in instance.objects.items():
            if type_name not in self.types:
                raise UPUsageError(f"{self.key} has no type {type_name!r}")
            for name in names:
                problem.add_object(Object(name, self.types[type_name]))
        for fact in instance.init:
            numeric = NUMERIC_FACT.fullmatch(fact.strip())
            if numeric:
                atom, value = self.atom(problem, numeric[1]), Fraction(numeric[2])
            else:
                atom, value = self.atom(problem, fact), True
            problem.set_initial_value(atom, value)
        criteria = Criteria(
            actors=tuple(instance.actors),
            happenings=self.happenings,
            preferences=tuple(tuple(row) for row in instance.preferences),
            concerns=tuple(instance.concerns),
            conventional=dict(instance.conventional),
            principals=dict(self.principals),
            budget=instance.budget,
        )
        return problem, criteria

    @staticmethod
    def atom(problem: Problem, text: str) -> FNode:
        """The fluent expression of a PDDL atom, ``"(service_up water_co)"``."""
        name, *args = re.findall(r"[^\s()]+", text)
        if not problem.has_fluent(name):
            raise UPUsageError(f"{text!r}: no fluent {name!r}")
        missing = [a for a in args if not problem.has_object(a)]
        if missing:
            raise UPUsageError(f"{text!r}: no objects {missing}")
        return problem.fluent(name)(*[problem.object(a) for a in args])


class RiskTopic(Topic):
    """A risk of the National Risk Register 2026."""

    #: the risk's number in the register
    nrr: str = ""


class PddlTopic(Topic):
    """A topic whose domain is a PDDL file. The file is the domain: the class
    only adds what PDDL has no word for, the happenings and the principals."""

    #: the path of the PDDL domain file
    path: str = ""

    def domain(self) -> Problem:
        problem = PDDLReader().parse_problem(self.path)
        assert isinstance(problem, Problem)
        self._problem = problem
        self.types = {t.name: t for t in problem.user_types}
        for fluent in problem.fluents:
            default = False if fluent.type.is_bool_type() else 0
            em = problem.environment.expression_manager
            (problem.fluents_defaults[fluent],) = em.auto_promote(default)
        return problem
