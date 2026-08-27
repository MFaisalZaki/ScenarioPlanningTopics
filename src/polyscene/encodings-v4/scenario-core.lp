%% scenario-core.lp -- the irreducible core of the scenario machine (v4).
%%
%% Every constraint here is a HARD requirement: a telling that violates
%% one is not a scenario at all, regardless of which judgment layers
%% are loaded on top. The requirements:
%%
%%   1. a complete initial state (closed-world completion of the
%%      compiled inits, so preconditions can read explicit falsity);
%%   2. pacing: at most one beat per step -- this CHOICE rule replaces
%%      the planner's exactly-one rule (the driver strips that rule
%%      expecting the pacing choice to live here);
%%   3. no vacuous beats: a beat must move the world;
%%   4. one telling, not fragments: silence is absorbing -- once the
%%      story stops, it stays stopped;
%%   5. a minimum length (min_len, capped by the queried horizon);
%%   6. the fence: the telling ends at the queried horizon, so no beat
%%      escapes judgment;
%%   7. the declared numeric scale: constant-delta effects saturate at
%%      the topic's numBound/3 instead of running off the scale (this
%%      restates the second planner rule the driver strips).
%%
%% Reads only planner predicates (holds/3, caused/3, occurs/2) and task
%% facts (variable/1, initialState/2, numVariable/1, numEffect/3,
%% numAssign/3) plus the interface's numBound/3. Depends on tuning.lp
%% (min_len).

% the numeric planner layer is loaded per task; a boolean-only topic
% has none of these and the rules reading them must go quiet
#defined numEffect/3.
#defined numAssign/3.
#defined numVariable/1.
#defined worldMoved/2.      % environment.lp; absent, nothing is exempted

%% ========================================================================
#program base.

% closed-world completion: compiled inits list only true atoms, but
% preconditions need explicit false values
holds(V, value(V,false), 0) :-
    variable(V), not initialState(V, value(V,true)), not numVariable(V).

#show occurs/2.

% the declared numeric scale (see the step rules below)
bounded(V) :- numBound(V, _, _).

% a scale must be a scale: one interval per variable, low end first
:- numBound(V, LB, UB), LB > UB.
:- numBound(V, LB, UB), numBound(V, LB2, UB2), (LB, UB) != (LB2, UB2).

%% ========================================================================
#program step(t).

% one beat per step at most; the driver strips the base encoding's
% exactly-one rule expecting the pacing choice to live here
{occurs(Action, t) : action(Action)} 1.
acted(t)   :- occurs(_, t).
stopped(t) :- not acted(t).

% no vacuous steps: a beat must move the world -- some fluent flips or
% a number moves; without this a beat can retell a standing fact as
% news. A nonzero delta counts as movement only on an UNBOUNDED
% variable: on a declared scale the delta saturates, so a beat pounding
% a number already at its bound moved nothing -- there the first clause
% judges it, by whether the caused value was already standing. An
% EXOGENOUS write (environment.lp) is the world's motion, not the
% beat's: a beat cannot hide its vacuity behind a drift tick that
% happens to share its step.
beatMoved(t) :- caused(V,Val,t), not holds(V,Val,t-1), not worldMoved(V,t).
beatMoved(t) :- occurs(A,t), numEffect(A,V,D), D != 0, not bounded(V).
beatMoved(t) :- occurs(A,t), numAssign(A,V,K), not holds(V,value(V,K),t-1).
:- acted(t), not beatMoved(t).

% story shape: silence is absorbing
:- acted(t), stopped(t-1), t > 1.

% --- the numeric scale ---------------------------------------------------
% The planner applies a constant numeric delta unboundedly; the driver
% strips that rule (the same seam that swaps the exactly-one action
% rule for the pacing choice) and this block re-states it: verbatim
% for a variable with no declared scale, SATURATING where the topic
% states numBound/3. Declaring a bound is a SEMANTIC claim -- an
% economy measured 0..9 stays 0..9, a further blow at the floor is
% absorbed -- and it also collapses the grounder's value range for V
% from O(horizon) to the scale's width. Constant-delta effects
% (numEffect/3) only: numAssign/3 is already O(1) for the grounder,
% and the expression forms keep the planner's own rules.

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

%% ========================================================================
#program check(t).

% minimum length, capped by the queried horizon: a telling runs at
% least min_len beats -- or fills the whole window when the window
% itself is shorter. Without the cap a horizon below min_len asks for
% a beat at a step that was never grounded and is silently UNSAT
:- query(t), t >= min_len, not acted(min_len).
:- query(t), t <  min_len, not acted(t).

% the telling ends at the QUERIED horizon: the story is judged at
% whichever horizon query/1 raises, and a beat past it would escape
% every family's check(t) judgment
:- query(t), occurs(_,TT), TT > t.
