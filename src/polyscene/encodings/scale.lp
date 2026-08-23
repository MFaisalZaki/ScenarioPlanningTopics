%% scale.lp -- the declared numeric scale: saturating constant-delta
%% effects.
%%
%% The planner applies a constant numeric delta unboundedly:
%%
%%   caused(V, value(V, X + D), t) :- occurs(A, t), numEffect(A, V, D),
%%                                    holds(V, value(V, X), t - 1).
%%
%% Unbounded is costly twice over. The grounder must enumerate every
%% REACHABLE value of V at every step, and the reachable interval widens
%% by the largest delta per beat -- so numeric grounding grows with the
%% horizon even after the planner's comparison rewrite. And it is often
%% false to the world: an economy measured on a 0..9 scale does not run
%% to -40, a market share does not fall past empty.
%%
%% A topic that declares numBound(V, LB, UB) (interface.lp) asserts the
%% scale: constant-delta effects on V SATURATE -- a delta that would
%% cross LB or UB lands ON the bound. That is a semantic claim, not an
%% optimization hint: any rule comparing V against another fluent (the
%% cameo doctrine's sanctions-reach, say) will see the clamped value, so
%% declare a bound only where saturation is the world's truth. The prize
%% for a true scale is that the grounder's value range for V collapses
%% from O(horizon) to the scale's width.
%%
%% The driver strips the planner's unbounded rule (engine.py, the same
%% strip-and-substitute seam that swaps the exactly-one action rule for
%% the pacing choice) and this module re-states it: verbatim for an
%% undeclared variable, saturating for a declared one. A topic with no
%% numBound facts therefore grounds exactly what the planner wrote --
%% this module is inert until a scale is declared.
%%
%% Constant-delta effects (numEffect/3) only: numAssign/3 writes a
%% constant the grounder already treats as O(1), and the expression
%% forms (numEffectExpr/numAssignExpr) keep the planner's own rules --
%% a topic mixing declared bounds with expression effects on the SAME
%% variable keeps the unbounded range and should not declare it.
%%
%% Reads planner predicates (occurs/2, numEffect/3, holds/3) and the
%% interface (numBound/3).

% the numeric planner layer is loaded per task; a boolean-only topic
% has none of these and the rules reading them must go quiet
#defined numEffect/3.

%% ========================================================================
#program base.

bounded(V) :- numBound(V, _, _).

% a scale must be a scale: one interval per variable, low end first
:- numBound(V, LB, UB), LB > UB.
:- numBound(V, LB, UB), numBound(V, LB2, UB2), (LB, UB) != (LB2, UB2).

%% ========================================================================
#program step(t).

% the planner's own rule, restated for the undeclared variables
caused(V, value(V, X + D), t) :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 not bounded(V).

% the declared ones saturate: in range the delta applies, past an end
% it lands on the end
caused(V, value(V, X + D), t) :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 numBound(V, LB, UB),
                                 X + D >= LB, X + D <= UB.
caused(V, value(V, LB), t)    :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 numBound(V, LB, _), X + D < LB.
caused(V, value(V, UB), t)    :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 numBound(V, _, UB), X + D > UB.
