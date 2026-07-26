"""The extension point: a Topic supplies one world to the engine.

The engine knows how to tell a sound story about *some* world; it knows
nothing about which. A Topic is the other half of that contract — the
world model, the rules that make it a world rather than a state machine,
the instance, and the voice that reads a solved model back as prose.

Subclass it, and `ScenarioEngine(MyTopic(...))` is a scenario planner
for your domain. Nothing in the engine changes.

The four required members answer four questions:

    domain      what CAN happen        (a PDDL domain: the action space)
    encodings   what SHOULD happen     (.lp rules: the topic's families,
                                        its ladders, its narration ledger)
    ground()    what IS the case       (an instance: the opening state)
    facts()     what was OBSERVED      (instance data the rules read)

`domain` and `encodings` are the world; `ground` and `facts` are one
window onto it. The split matters: the first two are fixed per topic,
the last two vary per run.

A fifth question is optional and answered by the constructor:

    spread      what makes two tellings DIFFERENT   (feature axes)

— because diversity is subjective, and which differences count is the
topic's judgement, not the engine's.

See the shipped `encodings/interface.lp` for the predicate-level
contract — every predicate a topic may supply the engine, and every
engine predicate a topic may read back.
"""

from abc import ABC, abstractmethod

from .scenario import Scenario


class Topic(ABC):

    #: how the topic names itself in the dump header and error messages
    name = 'topic'

    #: the Scenario subclass this topic's tellings are read back as —
    #: override to give the topic a voice (see Scenario's two hooks)
    scenario_class = Scenario

    #: the diversity asked of a run, set by __init__ below. A class
    #: default too, so a topic whose constructor ignores the question
    #: still answers it — no axes, one telling
    spread = ()

    def __init__(self, spread=()):
        """The diversity this topic's tellings are asked to have.

        `spread` names feature axes from the program's featureAxis/1
        table — the engine's own (features.lp) and any the topic
        declares — and every telling generated then differs from the
        others on the behaviour those axes span. Empty, the standing
        objectives decide and a run tells ONE story.

        Which differences count is the topic's call: story_length and
        cast_size span a different notion of "another story" than
        opening_sign and net_stance_drift do, and the engine has no
        opinion on which a topic means. It only enumerates what the
        chosen axes distinguish. How MANY tellings to take from that
        enumeration is not this question — it is the caller's cap,
        `k`, on ScenarioEngine.outcome().

        A subclass with its own constructor should pass the axes
        through (`super().__init__(spread=spread)`); one that leaves
        them out simply never asks for a spread."""
        self.spread = tuple(spread or ())

    # --- the world (fixed per topic) --------------------------------------

    @property
    @abstractmethod
    def domain(self):
        """Path to the PDDL domain: the action space, as the engine's
        planner compiles it. Every action becomes an `action(...)` term
        carrying its preconditions and effects."""

    @property
    @abstractmethod
    def encodings(self):
        """The topic's own `.lp` files, as an iterable of paths. Loaded
        AFTER the engine's own `encodings/`, though clingo resolves the program
        globally so this is a reading order, not a requirement.

        This is where the topic's ladders, its own implausibility
        families, its family→pool map and caps, and its narration ledger
        live."""

    # --- the instance (varies per run) ------------------------------------

    @abstractmethod
    def ground(self):
        """The instance, as a `unified_planning` task parsed from
        `domain` with its init state filled in.

        The engine starts from a finished board: whatever a topic knows
        about the opening world — curated tables, classified observations
        — belongs in the init state here, so that solving, validation and
        narration all see the same world by construction."""

    @abstractmethod
    def facts(self, task):
        """The instance's observed data as ASP source text: one fact per
        line, read by the topic's own rules.

        Values in task spelling should go out wrapped in `@q(...)`, the
        engine's spelling bridge, which respells them to the encoding's
        underscores at grounding time. Return `''` for a topic whose
        rules need no instance data beyond the init state."""

    # --- optional ---------------------------------------------------------

    def validate(self, planner, scenario):
        """Whether a solved telling is a genuine plan of the task.

        Defaults to the planner's own validation, which is what you want
        unless the topic strips or rewrites actions on the way out."""
        return planner.validate(scenario.plan)
