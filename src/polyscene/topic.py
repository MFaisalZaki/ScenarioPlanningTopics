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

import re
from abc import ABC, abstractmethod

from .scenario import Scenario


class Topic(ABC):

    #: how the topic names itself in the dump header and error messages
    name = 'topic'

    #: the Scenario subclass this topic's tellings are read back as —
    #: override to give the topic a voice (see Scenario's two hooks)
    scenario_class = Scenario

    #: Extra predicates in THIS topic's encodings whose first string
    #: argument names a domain fluent, respectively an action class.
    #: `check()` reads the engine's own read-backs without being told
    #: anything (holds1/holds2/event1..4/numval are the seam, and every
    #: topic uses them); these two say which of the topic's OWN tables
    #: carry domain vocabulary, so a typo in one is caught too.
    #:
    #:     fluent_predicates = ('tieRel', 'ladderRank')
    #:     class_predicates  = ('thawClass', 'escalationLevel')
    #:
    #: Leaving them empty costs only coverage, never correctness.
    fluent_predicates = ()
    class_predicates = ()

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

    # --- the sanity check -------------------------------------------------
    #
    # The dangerous failure mode in this architecture is not an error, it
    # is SILENCE. Every read-back on the interface seam is declared
    # `#defined` -- which is precisely what lets a topic run against any
    # SUBSET of the engine's layers, so a dropped layer makes dependent
    # rules go quiet instead of failing to ground. The price is paid
    # here: `holds1("pegged", C, t-1)` against a BINARY fluent grounds
    # cleanly, fires never, and costs nothing. The rule is dead, the
    # charge it was supposed to levy is never levied, and the only
    # symptom is a family that never appears in any ledger.
    #
    # So the same property that makes the seam survivable makes typos
    # invisible, and nothing else in the pipeline can catch them: clingo
    # is right to accept the rule, and the solver is right to find a
    # model. Only a cross-reference against the compiled task can tell.

    #: engine read-backs whose first string argument names a domain
    #: FLUENT, and the arity the citation therefore claims
    _FLUENT_READS = re.compile(r'\bholds([12])\(\s*"([A-Za-z0-9_\-]+)"')
    #: ...and a domain FUNCTION (the numeric read)
    _NUMBER_READS = re.compile(r'\bnumval\(\s*variable\(\(\s*"([A-Za-z0-9_\-]+)"')
    #: engine read-backs whose first string argument names an ACTION
    #: CLASS, and the parameter count the citation therefore claims
    _CLASS_READS = re.compile(r'\bevent([1-4])\(\s*"([A-Za-z0-9_\-]+)"')

    @staticmethod
    def _spell(name):
        """One spelling for both sides of the seam: the task writes
        dashes, the encodings write underscores."""
        return str(name).replace('-', '_')

    def check(self, task):
        """Cross-reference the topic's encodings against its compiled
        task, and report every citation that can never fire.

        Returns a list of `(path, lineno, citation, problem)`. Empty is
        the good answer. `ScenarioEngine` calls this at compile time and
        warns, so a topic gets told without having to ask — and a run
        under `-W error::UserWarning` turns that warning into a gate,
        which is the whole of what a CI step needs. There is no separate
        lint entry point on purpose: this one is on the path every run
        already takes, so it cannot go stale.

        Four checks, all static:

          1. every fluent named in a `holds1`/`holds2` read-back exists
          2. ...and is read at the arity the domain declares for it
          3. every function named in a `numval` read-back exists
          4. every action class named in an `event1..4` read-back
             exists, and is read at its true parameter count

        Plus the same name checks over `fluent_predicates` and
        `class_predicates`, the topic's own vocabulary tables.

        Generic by construction: the four read-backs above are the
        engine's half of `interface.lp`, so they mean the same thing in
        every topic, and nothing here names a fluent, an action or a
        constant of any particular world."""
        fluents = {self._spell(f.name): f.arity for f in task.fluents}
        actions = {self._spell(a.name): len(a.parameters) for a in task.actions}
        # or-split variants (`name_0`, `name_1`) fold back to the lifted
        # name, which is what the reification layer shows and therefore
        # what an encoding cites
        actions = {re.sub(r'_\d+$', '', n): k for n, k in actions.items()}

        extra_f = '|'.join(map(re.escape, self.fluent_predicates))
        extra_c = '|'.join(map(re.escape, self.class_predicates))
        extra_f = re.compile(r'\b(?:%s)\(\s*"([A-Za-z0-9_\-]+)"' % extra_f) if extra_f else None
        extra_c = re.compile(r'\b(?:%s)\(\s*"([A-Za-z0-9_\-]+)"' % extra_c) if extra_c else None

        problems = []
        for path in map(str, self.encodings):
            with open(path) as f:
                for n, line in enumerate(f, 1):
                    # comments are prose and routinely discuss the
                    # vocabulary; only rules are citations
                    line = line.split('%', 1)[0]
                    if not line.strip():
                        continue

                    def report(what, why):
                        problems.append((path, n, what, why))

                    for used, name in self._FLUENT_READS.findall(line):
                        name = self._spell(name)
                        if name not in fluents:
                            report(f'holds{used}("{name}", …)',
                                   'no such fluent in the domain')
                        elif fluents[name] != int(used):
                            report(f'holds{used}("{name}", …)',
                                   f'the domain declares it with arity '
                                   f'{fluents[name]}')
                    for name in self._NUMBER_READS.findall(line):
                        if self._spell(name) not in fluents:
                            report(f'numval(variable(("{name}", …)))',
                                   'no such function in the domain')
                    for used, name in self._CLASS_READS.findall(line):
                        name = self._spell(name)
                        if name not in actions:
                            report(f'event{used}("{name}", …)',
                                   'no such action in the domain')
                        elif actions[name] != int(used):
                            report(f'event{used}("{name}", …)',
                                   f'the action takes {actions[name]} '
                                   f'parameter(s)')
                    for name in (extra_f.findall(line) if extra_f else ()):
                        if self._spell(name) not in fluents:
                            report(f'…("{name}")', 'no such fluent in the domain')
                    for name in (extra_c.findall(line) if extra_c else ()):
                        if self._spell(name) not in actions:
                            report(f'…("{name}")', 'no such action in the domain')
        return problems
