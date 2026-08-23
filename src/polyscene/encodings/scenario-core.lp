%% scenario-core.lp -- the irreducible core of the scenario machine.
%%
%% Generation and pacing that every telling needs regardless of which
%% concern layers are present: the closed-world completion of the
%% initial state, the at-most-one-beat-per-step choice that replaces the
%% planner's exactly-one rule (the driver strips that rule expecting the
%% pacing choice to live here), silence being absorbing, no vacuous
%% beats, a minimum length, and the fence that ends the telling at the
%% queried horizon.
%%
%% Reads only planner predicates (holds/3, caused/3, occurs/2) and task
%% facts (variable/1, initialState/2, numVariable/1, numEffect/3,
%% numAssign/3). Depends on tuning.lp (min_len).

% the numeric planner layer is loaded per task; a boolean-only topic
% has none of these and the rules reading them must go quiet
#defined numEffect/3.
#defined numAssign/3.
#defined numVariable/1.

%% ========================================================================
#program base.

% closed-world completion: compiled inits list only true atoms, but
% preconditions need explicit false values
holds(V, value(V,false), 0) :-
    variable(V), not initialState(V, value(V,true)), not numVariable(V).

#show occurs/2.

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
% variable: on a declared scale (numBound -> bounded, scale.lp) the
% delta saturates, so a beat pounding a number already at its bound
% moved nothing -- there the first clause judges it, by whether the
% caused value was already standing. #defined so a load set without
% scale.lp keeps the legacy reading.
#defined bounded/1.
beatMoved(t) :- caused(V,Val,t), not holds(V,Val,t-1).
beatMoved(t) :- occurs(A,t), numEffect(A,V,D), D != 0, not bounded(V).
beatMoved(t) :- occurs(A,t), numAssign(A,V,K), not holds(V,value(V,K),t-1).
:- acted(t), not beatMoved(t).

% story shape: silence is absorbing
:- acted(t), stopped(t-1), t > 1.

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
% every family's check(t) judgment. The driver grounds one check
% instantiation, at the horizon, so today the guard is belt-and-braces
% -- but it is what lets check(t) be instantiated at several horizons
% at all (a deepening driver, or a dump grounded wider than it queries)
:- query(t), occurs(_,TT), TT > t.
