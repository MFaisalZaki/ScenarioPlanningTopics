%% =====================================================================
%% signature.lp — the behaviour signature: the WHOLE relation between
%% the countries at the horizon.
%% =====================================================================
%%
%% relation/3 is THE projected rule: one atom per relation that holds
%% between a pair of countries when the story ends. Two futures are the
%% same behaviour iff they land the world in the same relation
%% configuration; under `--project --models=0` clingo enumerates ONE
%% plan per distinct configuration — all possible futures from a single
%% solve call, no forbid loop, no re-grounding. Everything else in a
%% model (the concrete action order, untracked fluents) is witness
%% detail.

%% ---- vocabulary derived from the compiled task ----------------------

%% The compiler types every object with has(Object, type("...")) facts.
country(C) :- has(C, type("country")).

%% One canonical orientation per unordered pair (term order A < B);
%% consumed here for the symmetric relations and by strata.lp.
dyad(A, B) :- country(A), country(B), A < B.

%% ---- the relation vocabulary ----------------------------------------

%% Symmetric relations (the PDDL effects always set both directions):
%% probed on the canonical dyad only, so a pair contributes one atom,
%% not two mirror copies. The ladder's neutral level is not listed — it
%% is the default: a dyad with no ladder atom in the signature is
%% neutral.
symmetricRel("tense"). symmetricRel("hostile"). symmetricRel("in_conflict").
symmetricRel("partners"). symmetricRel("talks").

%% Directed relations: every ordered pair stands for itself.
directedRel("sanctions"). directedRel("aid").

%% Static traits (adjacent, allied, dependent, ...) are set in the init
%% and never change, so they are identical in every future and carry no
%% distinguishing information — they stay out of the signature.

%% ---- the final relation vector ---------------------------------------

%% Fluent atoms arrive from the planner encoding in the shape
%%   holds(variable((Name, A, B)), value(variable((Name, A, B)), true), T);
%% `horizon` is a program constant supplied by the driver (-c horizon=N).
relation(N, A, B) :- holds(variable((N, A, B)), value(variable((N, A, B)), true), horizon),
                     symmetricRel(N), dyad(A, B).
relation(N, A, B) :- holds(variable((N, A, B)), value(variable((N, A, B)), true), horizon),
                     directedRel(N), country(A), country(B), A != B.

%% ---- enumeration is modulo the relation vector -----------------------

#project relation/3.

%% Shown so the driver can read the class identity off each model
%% (occurs/2 stays shown via the planner encoding for plan extraction).
#show relation/3.
