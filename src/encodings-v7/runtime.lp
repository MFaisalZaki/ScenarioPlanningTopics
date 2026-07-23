%% runtime.lp -- the engine's one and only #script (python) block.
%%
%% Split out because clingo script blocks share a single namespace and
%% execute in load order: a second definition of main/1 (or of @base,
%% @q, @pddl) would silently shadow the first. Keeping exactly one
%% script block in the whole program removes that hazard.
%%
%% This file is MANDATORY, not optional: @base/1 is called during
%% grounding of the reification rules (event1(@base(N),A,t) :- ...), so
%% the program will not ground without it. @q and @pddl are the topic's
%% spelling bridges to the driver. main/1 is the standalone CLI entry
%% (`clingo <dump>.lp`); the multi-shot driver does its own grounding
%% and never calls it.
%%
%% The block below is byte-for-byte the script that lived at the tail of
%% scenario-engine.lp.

#script (python)
import re
from clingo.symbol import String, SymbolType

def base(name):
    """Fold a compiled action-variant name back to the lifted name:
    the disjunctive-conditions remover splits or-preconditions into
    "name_0", "name_1", ... variants."""
    return String(re.sub(r'_[0-9]+$', '', name.string))

def q(name):
    """A task name as the encoding spells it: dashes to underscores.
    The driver dumps every task-vocabulary value wrapped in @q, so
    its facts join the compiled task facts by spelling."""
    return String(name.string.replace('-', '_'))

def pddl(term):
    """constant("united_states") or "in_conflict" back to the task
    vocabulary: united-states, in-conflict. The shown report atoms
    (focalCountry/antagonistCountry) go out through @pddl, so the
    driver reads them verbatim."""
    s = (term.string if term.type == SymbolType.String
         else term.arguments[0].string)
    return String(s.replace('_', '-'))

def main(prg):
    """CLI entry, so a dumped program is directly runnable (`clingo
    sandbox/<date>.lp`): reproduce the driver's multi-shot protocol —
    ground base + step(1..horizon) + check(horizon), horizon being
    the dump's #const, raise the query external, solve. The driver
    itself never calls this (the clingo API only runs main under the
    clingo application)."""
    from clingo import Function, Number
    h = prg.get_const('horizon').number
    prg.ground([('base', []), ('check', [Number(h)])]
               + [('step', [Number(t)]) for t in range(1, h + 1)])
    prg.assign_external(Function('query', [Number(h)]), True)
    prg.solve()
#end.
