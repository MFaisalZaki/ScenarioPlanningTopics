%% Behaviour signature — ASP port of the SMT StatesStatus + EventArcs dims.
%%
%% Self-contained: everything task-facing is derived here from the compiled
%% program's own atoms (has/2 typing, action/1 declarations, occurs/2), so
%% the Python driver only loads files and reads models.
%%
%% Diversity is solver-native: the #project directives at the bottom make
%% clingo enumerate one model per distinct sigStatus/sigArc valuation
%% (run with --project). Two futures are the same behaviour iff they agree
%% on every signature atom.

%% ---- vocabulary derived from the compiled task ----------------------

country(C) :- has(C, type("country")).
dyad(A, B) :- country(A), country(B), A < B.   % one direction per pair:
                                               % relations are symmetric by
                                               % domain invariant

% compiled action names (the tuple arities cover this domain's 2-4 params)
actionName(N) :- action(action((N, _))).
actionName(N) :- action(action((N, _, _))).
actionName(N) :- action(action((N, _, _, _))).
actionName(N) :- action(action((N, _, _, _, _))).

% the disjunctive-conditions remover names or-branch variants <base>_<i>;
% @basename strips the index so every variant maps to its lifted action —
% the lifted analogue of parse_grounded on the SMT side
#script (python)
import re
from clingo.symbol import String

def basename(n):
    m = re.fullmatch(r'(.+)_\d+', n.string)
    return String(m.group(1) if m else n.string)
#end.

baseOf(N, @basename(N)) :- actionName(N).

%% ---- the security ladder and tracked relations ----------------------

ladder("neutral", 0). ladder("tense", 1). ladder("hostile", 2). ladder("in_conflict", 3).

% RELATION_FLUENTS from fbi-approach main.py (renamed): the final-state
% signature tracks the ladder above neutral plus the orthogonal trade tie
trackedRelation("tense"). trackedRelation("hostile").
trackedRelation("in_conflict"). trackedRelation("partners").

%% ---- final relation vector (StatesStatus) ---------------------------

sigStatus(N, A, B) :- holds(variable((N, A, B)), value(variable((N, A, B)), true), horizon),
                      trackedRelation(N), dyad(A, B).

%% ---- decisive-event arcs (EventArcs) --------------------------------
%% ARCS_TRACK from fbi-approach main.py: who ever attacked/struck whom,
%% who backed an ally or joined a war (initiator, target), and how each
%% domestic crisis resolved (country only). Tracked params are prefixes,
%% so projection keeps the leading tuple positions.

arc2("attack"). arc2("strike"). arc2("back_ally"). arc2("join_war").
arc1("concede"). arc1("crackdown"). arc1("divert").

arcFired((B, X0, X1)) :- occurs(action((N, X0, X1)), _),       baseOf(N, B), arc2(B).
arcFired((B, X0, X1)) :- occurs(action((N, X0, X1, _)), _),    baseOf(N, B), arc2(B).
arcFired((B, X0, X1)) :- occurs(action((N, X0, X1, _, _)), _), baseOf(N, B), arc2(B).
arcFired((B, X0)) :- occurs(action((N, X0, _)), _),            baseOf(N, B), arc1(B).
arcFired((B, X0)) :- occurs(action((N, X0, _, _)), _),         baseOf(N, B), arc1(B).

sigArc(G) :- arcFired(G).

%% ---- enumeration is modulo the signature ----------------------------

#project sigStatus/3.
#project sigArc/1.

#show sigStatus/3.
#show sigArc/1.
