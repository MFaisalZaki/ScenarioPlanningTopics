%% =====================================================================
%% shape.lp — scenario shape: every step must MATTER.
%% =====================================================================
%%
%% THE IDEA. Nothing in the planning encoding stops a "scenario" from
%% padding its horizon with filler — toggling a fluent back and forth,
%% or performing an action whose effects nothing ever depends on. Such
%% plans are legal but they are not stories: an analyst reading a
%% ten-step future expects ten steps that each advance the plot. This
%% file (the ASP port of the SMT ScenarioShape dimension) imposes two
%% hard requirements on every timestep:
%%
%%   no vacuous steps — the action must actually change the state;
%%   justification    — the change must leave a causal mark: either a
%%                      later action reads it, or it survives to the end
%%                      of the horizon and is part of where the world
%%                      lands.
%%
%% WHY HARD CONSTRAINTS AND NOT COSTS. Filler steps do not make a future
%% less plausible, they make it not-a-scenario: a padded telling and its
%% unpadded core are the same behaviour, so admitting both would let the
%% projection pick a degenerate representative. Shape is about
%% WELL-FORMEDNESS of every telling, hence integrity constraints, not
%% weak constraints (contrast plausibility.lp / realism.lp).
%%
%% WHY THERE IS NO full_horizon RULE. The SMT dimension also demanded
%% "use the whole horizon". ASPPlanner's sequential encoding already
%% grounds `1 { occurs(A, T) } 1` for every step — exactly one action per
%% timestep, no no-op in the vocabulary — so full-horizon holds by
%% construction here.
%%
%% TIMESTEP CONVENTION (used throughout): an action occurring at T reads
%% the state at T-1 and its effects define the state at T. time/1 is
%% shimmed in by the driver as time(0..horizon).

%% Convenience projection: the fluent atoms of the planner encoding are
%% verbose (holds(variable(V), value(V, true), T)); trueAt/2 abbreviates
%% "boolean fluent V is true at T" for everything below.
trueAt(V, T) :- holds(V, value(V, true), T).

% ---- no vacuous steps ----
%% A step T "changed the world" if some fluent flipped in EITHER polarity
%% (false->true, true->false), or some numeric fluent took a value it did
%% not have at T-1. Numeric effects in this domain are nonzero constant
%% deltas, so a numeric-effect action always registers — mirroring the
%% SMT dimension, which exempted those actions for the same reason.
changed(T) :- trueAt(V, T), not trueAt(V, T-1), time(T), T > 0.
changed(T) :- trueAt(V, T-1), not trueAt(V, T), time(T), T > 0.
changed(T) :- numval(V, X, T), not numval(V, X, T-1), numVariable(V), time(T), T > 0.
%% The teeth: a step that changed nothing is forbidden. (T > 0 because
%% step 0 is the initial state, not an action.)
:- time(T), T > 0, not changed(T).

% ---- causal-chain justification ('outcome' anchoring) ----
%% A change can still be pointless: flip a fluent, flip it back, nobody
%% noticed. Justification demands each step leave a MARK. The mark of
%% step T is a fluent it flipped; the mark counts if
%%   (a) the flipped value persists unbroken until some LATER action
%%       reads it as a precondition (the step enabled something), or
%%   (b) the flipped value persists to the horizon (the step shaped the
%%       final state — the SMT stack's 'outcome' anchoring mode).
%%
%% First, what each step flipped, by polarity:
addFlip(V, T) :- trueAt(V, T), not trueAt(V, T-1), time(T), T > 0.
delFlip(V, T) :- trueAt(V, T-1), not trueAt(V, T), time(T), T > 0.

%% heldTrue(V, T, T2): V was flipped true at T and has stayed true through
%% T2 — defined inductively (base: the flip step itself; step: still true
%% one step later). heldFalse mirrors it for deletions. These intervals
%% are what "persists unbroken" means: if somebody re-flips V in between,
%% the chain breaks and the original mark no longer counts.
heldTrue(V, T, T)  :- addFlip(V, T).
heldTrue(V, T, T2) :- heldTrue(V, T, T2-1), trueAt(V, T2), time(T2).
heldFalse(V, T, T)  :- delFlip(V, T).
heldFalse(V, T, T2) :- heldFalse(V, T, T2-1), not trueAt(V, T2), time(T2).

%% "Read by a later action" = the fluent appears as a positive
%% precondition. (Negative preconditions are not treated as reads: an
%% action enabled by the ABSENCE of a mark is not consuming that step's
%% contribution.)
reads(A, V) :- precondition(A, V, value(V, true)).

%% The four ways a step T is justified:
%%   1. its added mark held through T2-1's state and the action at T2+1..
%%      — by the timestep convention, an action at T2+1 reads state T2,
%%      so the mark must have held through T2;
%%   2. its added mark survives to the horizon (part of the outcome);
%%   3. its deleted mark survives to the horizon (removals shape the
%%      outcome too: a severed trade tie that stays severed is a mark);
%%   4. the action moved a numeric fluent — the delta itself is a lasting
%%      mark (exact later cancellation is an accepted approximation,
%%      exactly as in the SMT dimension).
justified(T) :- heldTrue(V, T, T2), occurs(A, T2+1), reads(A, V).
justified(T) :- heldTrue(V, T, horizon).
justified(T) :- heldFalse(V, T, horizon).
justified(T) :- occurs(A, T), numEffect(A, _, _).
%% The teeth: every step must be justified.
:- time(T), T > 0, not justified(T).

%% Declared #defined because purely boolean tasks ground none of these
%% (the numeric predicates come from ASPPlanner's numeric-fluent support).
#defined numEffect/3.
#defined numval/3.
#defined numVariable/1.
