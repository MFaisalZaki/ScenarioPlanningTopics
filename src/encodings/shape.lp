%% Scenario shape — ASP port of the SMT ScenarioShape constraint dimension.
%%
%% full_horizon needs no rule here: the sequential-horizon encoding's
%% `1 {occurs(A,T)} 1` forces an action at every step — there is no no-op.
%%
%% no_vacuous_steps: every step must change the state. One action fires per
%% step, so "the state changed at T" and "the action's effects flipped
%% something" coincide. Both polarities count, and numeric deltas count
%% (they are nonzero constants, so a numeric-effect action always passes —
%% the SMT dimension exempts those actions for the same reason).
%%
%% justified (the SMT 'outcome' mode): every step must leave a causal mark —
%% some fluent it flipped is either read by a later action while still
%% holding (readers = positive precondition occurrences), or its flipped
%% polarity persists to the final state. Actions with numeric effects are
%% justified outright: the delta is itself a lasting mark (exact
%% cancellation by later actions is an accepted approximation, as in SMT).
%% Timestep convention: an action at T reads state T-1 and lands effects at
%% T, so a reader at T2 needs the mark to hold through T2-1.

trueAt(V, T) :- holds(V, value(V, true), T).

% ---- no vacuous steps ----
changed(T) :- trueAt(V, T), not trueAt(V, T-1), time(T), T > 0.
changed(T) :- trueAt(V, T-1), not trueAt(V, T), time(T), T > 0.
changed(T) :- numval(V, X, T), not numval(V, X, T-1), numVariable(V), time(T), T > 0.
:- time(T), T > 0, not changed(T).

% ---- causal-chain justification ('outcome' anchoring) ----
addFlip(V, T) :- trueAt(V, T), not trueAt(V, T-1), time(T), T > 0.
delFlip(V, T) :- trueAt(V, T-1), not trueAt(V, T), time(T), T > 0.

heldTrue(V, T, T)  :- addFlip(V, T).
heldTrue(V, T, T2) :- heldTrue(V, T, T2-1), trueAt(V, T2), time(T2).
heldFalse(V, T, T)  :- delFlip(V, T).
heldFalse(V, T, T2) :- heldFalse(V, T, T2-1), not trueAt(V, T2), time(T2).

reads(A, V) :- precondition(A, V, value(V, true)).

justified(T) :- heldTrue(V, T, T2), occurs(A, T2+1), reads(A, V).
justified(T) :- heldTrue(V, T, horizon).
justified(T) :- heldFalse(V, T, horizon).
justified(T) :- occurs(A, T), numEffect(A, _, _).
:- time(T), T > 0, not justified(T).

#defined numEffect/3.
#defined numval/3.
#defined numVariable/1.
