%% =====================================================================
%% signature.lp — the behaviour signature: WHAT makes two futures count
%% as different scenarios.
%% =====================================================================
%%
%% THE IDEA. A planner can emit thousands of action sequences that any
%% analyst would call "the same story told in a different order". To
%% generate DIVERSE futures we need an equivalence relation over plans —
%% a *behaviour signature* — and then we want exactly one representative
%% plan per equivalence class. This file defines that signature as two
%% sets of atoms (it is the ASP port of the SMT stack's StatesStatus +
%% EventArcs dimensions):
%%
%%   sigStatus/3 — WHERE THE WORLD LANDS: the final-state relation vector,
%%                 i.e. which tracked relation (tense / hostile /
%%                 in_conflict / partners) holds for which country pair at
%%                 the horizon.
%%   sigArc/1   — WHAT DECISIVELY HAPPENED ON THE WAY: which "reader
%%                 remembers this" events ever fired (who attacked whom,
%%                 who backed an ally, how a domestic crisis resolved),
%%                 regardless of when.
%%
%% Two futures are THE SAME BEHAVIOUR iff they agree on every sigStatus
%% and sigArc atom.
%%
%% WHY IN ASP AND NOT IN THE DRIVER. clingo's #project directive makes
%% diversity solver-native: `--project` enumerates one model per distinct
%% valuation of the projected atoms. The SMT stack had to run a forbid
%% loop — find a plan, assert "not this signature again", re-solve —
%% paying a solver call per future and never knowing when the space was
%% exhausted. Here a SINGLE solve call walks the whole class space, and a
%% counting solve reports its exact size. The Python driver only loads
%% files and reads models off the iterator.
%%
%% HOW IT CONNECTS. Everything task-facing is derived from the compiled
%% program's own atoms — has/2 typing facts, action/1 declarations,
%% occurs/2 and holds/3 from ASPPlanner's sequential encoding — so this
%% file is self-contained: no Python-side fact injection is needed. The
%% other encodings reuse vocabulary defined here (dyad/2, ladder/2,
%% baseOf/2, actionName/1), which is why they declare those predicates
%% #defined rather than redefining them.

%% ---- vocabulary derived from the compiled task ----------------------

%% The compiler types every object with has(Object, type("...")) facts.
%% country/1 picks out the actors of the domain.
country(C) :- has(C, type("country")).

%% All tracked relations are symmetric by domain invariant (the PDDL
%% effects always set both directions), so a pair should contribute ONE
%% signature atom, not two mirror copies. dyad/2 fixes a canonical
%% orientation with the term order A < B; every rule that talks about a
%% pair goes through it.
dyad(A, B) :- country(A), country(B), A < B.   % one direction per pair:
                                               % relations are symmetric by
                                               % domain invariant

%% Action names live inside nested function terms:
%%   action(action(("attack", constant("alden"), constant("borvia"), ...)))
%% The tuple arity varies with the action's parameter count (this domain
%% uses 2-4 parameters), so one rule per arity extracts the name N.
% compiled action names (the tuple arities cover this domain's 2-4 params)
actionName(N) :- action(action((N, _))).
actionName(N) :- action(action((N, _, _))).
actionName(N) :- action(action((N, _, _, _))).
actionName(N) :- action(action((N, _, _, _, _))).

%% ASPPlanner's disjunctive-conditions compiler splits an action with an
%% (or ...) precondition into variants named <base>_0, <base>_1, ... All
%% variants are THE SAME EVENT to a reader, so arcs must key on the base
%% name — otherwise "attack via or-branch 0" and "attack via or-branch 1"
%% would spuriously count as different behaviours. @basename strips the
%% _<i> suffix (the lifted analogue of parse_grounded on the SMT side);
%% a #script block is the clean way to do string surgery in clingo.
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

%% The escalation ladder, least to most severe, with numeric ranks.
%% Declared here because it belongs to the signature vocabulary;
%% strata.lp consumes it to compare initial vs final severity levels.
ladder("neutral", 0). ladder("tense", 1). ladder("hostile", 2). ladder("in_conflict", 3).

%% Which relations enter the final-state signature. Everything on the
%% ladder above neutral (neutral is the default — recording it would add
%% no information), PLUS the trade tie: partners is deliberately tracked
%% even though it is not a severity level, because the economic track is
%% ORTHOGONAL to the security ladder — "at war but still trading" and
%% "at war, ties severed" are different worlds for an analyst.
% RELATION_FLUENTS from fbi-approach main.py (renamed): the final-state
% signature tracks the ladder above neutral plus the orthogonal trade tie
trackedRelation("tense"). trackedRelation("hostile").
trackedRelation("in_conflict"). trackedRelation("partners").

%% ---- final relation vector (StatesStatus) ---------------------------

%% One atom per tracked relation that holds for a canonical dyad at the
%% horizon. Fluent atoms arrive from the planner encoding in the shape
%% holds(variable((Name, A, B)), value(variable((Name, A, B)), true), T);
%% `horizon` is a program constant supplied by the driver (-c horizon=N).
%% Only the canonical direction is probed — the symmetric-invariant twin
%% would be redundant.
sigStatus(N, A, B) :- holds(variable((N, A, B)), value(variable((N, A, B)), true), horizon),
                      trackedRelation(N), dyad(A, B).

%% ---- decisive-event arcs (EventArcs) --------------------------------
%% ARCS_TRACK from fbi-approach main.py: who ever attacked/struck whom,
%% who backed an ally or joined a war (initiator, target), and how each
%% domestic crisis resolved (country only). Tracked params are prefixes,
%% so projection keeps the leading tuple positions.

%% Which events count as decisive, and how many leading parameters the
%% news-reader actually distinguishes:
%%   dyadicArc — dyadic events, tracked as (base, initiator, target). attack/
%%          strike/join_war open wars; back_ally declares a side;
%%          lift_sanctions (v8) is the landmark of a resolution story.
%%          The remaining parameters (e.g. the target's population group,
%%          the defended ally) are execution detail, not identity.
%%   domesticArc — country-level decisive moves, tracked by the acting
%%          country alone: WHO conceded/cracked down/diverted is the
%%          story (the population-group argument is bookkeeping), and
%%          WHO stood down (v8 demobilize) is the reader-salient turn of
%%          a de-escalation arc. recover is deliberately NOT an arc —
%%          routine rebuilding is witness detail, not identity.
dyadicArc("attack"). dyadicArc("strike"). dyadicArc("back_ally"). dyadicArc("join_war").
dyadicArc("lift_sanctions").
domesticArc("concede"). domesticArc("crackdown"). domesticArc("divert").
domesticArc("demobilize").

%% "Ever fired": the timestep is projected away (the `_`), because WHEN
%% the decisive event happened is telling, not behaviour — that is what
%% keeps a portfolio from being eight copies of the same war started on
%% different days. One rule per occurs-tuple arity, as with actionName;
%% baseOf folds or-branch variants back onto their lifted event.
arcFired((B, X0, X1)) :- occurs(action((N, X0, X1)), _),       baseOf(N, B), dyadicArc(B).
arcFired((B, X0, X1)) :- occurs(action((N, X0, X1, _)), _),    baseOf(N, B), dyadicArc(B).
arcFired((B, X0, X1)) :- occurs(action((N, X0, X1, _, _)), _), baseOf(N, B), dyadicArc(B).
arcFired((B, X0)) :- occurs(action((N, X0)), _),               baseOf(N, B), domesticArc(B).
arcFired((B, X0)) :- occurs(action((N, X0, _)), _),            baseOf(N, B), domesticArc(B).
arcFired((B, X0)) :- occurs(action((N, X0, _, _)), _),         baseOf(N, B), domesticArc(B).

%% The arc enters the signature as a single-argument atom wrapping the
%% tracked tuple, so #project needs only one directive for all arcs.
sigArc(G) :- arcFired(G).

%% ---- enumeration is modulo the signature ----------------------------

%% The punchline: project the model space onto the signature atoms.
%% Under `--project --models=0` clingo enumerates ONE model per distinct
%% sigStatus/sigArc valuation — one plan per behaviour class, no forbid
%% loop, no re-grounding. Everything else in the model (the concrete
%% action order, untracked fluents) is witness detail.
#project sigStatus/3.
#project sigArc/1.

%% Shown so the driver can read the class identity off each model
%% (occurs/2 stays shown via the planner encoding for plan extraction).
#show sigStatus/3.
#show sigArc/1.
