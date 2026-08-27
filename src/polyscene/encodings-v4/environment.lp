%% environment.lp -- the world's own motion (v4, NEW).
%%
%% Until now the world moved only when an actor moved: every state
%% change rode a beat. But the scenario literature's driving forces
%% are substantially EXOGENOUS -- economies drift, elections arrive on
%% schedule, attrition accumulates whether or not anyone acts. Wack's
%% predetermined element is a future already in motion; v4's trend/2
%% could only DEMAND that future, leaving the story to arrange it
%% through beats. This module supplies the MECHANISM: declared
%% dynamics that play out on their own. The doctrine split:
%%
%%   driving-forces.lp     the analyst's claims about the future -- hard
%%                 constraints, loud when unmeetable
%%   environment.lp  the world model of autonomous change -- quiet
%%                 mechanism, judged by nothing (nothing chose)
%%
%% A predetermined element is then typically both: a drift row (the
%% mechanism) and a trend row (the analyst's check that it plays out).
%%
%% The tables (interface.lp declares them; all inert when absent):
%%
%%   drift(V, D, P)          numeric V moves by D every P steps
%%   driftWhile(V, D, P, W)  ...only while compiled boolean W holds
%%                           (read at t-1, the state the step found)
%%   scheduledEvent(E, TT)         named exogenous event E occurs at step TT
%%   eventSets(E, V, B)      E sets boolean V to B (true|false)
%%   eventAdds(E, V, D)   E moves numeric V by D
%%
%% Because both channels are facts, they serve two authors: the TOPIC
%% ships standing dynamics (attrition, recovery, the electoral
%% calendar), and the ANALYST injects per-run shocks -- the
%% literature's wild card as an event.
%%
%% SEMANTICS (the four decisions, resolved):
%%   1. BEAT WINS: if the occurring action's effect tables claim V at
%%      t, every exogenous write to V defers that step -- agency over
%%      momentum. (A conditional effect claims its variable even when
%%      its condition fails: conservative, and safe.)
%%   2. THE WORLD DOES NOT PAUSE: dynamics run to the horizon whether
%%      or not the telling has stopped -- the close includes trailing
%%      drift, which is exactly what "already in motion" means.
%%   3. NOTHING IS CHARGED: drift and scheduled events are declared
%%      certainties; the plausibility families judge choices. Beats
%%      REACTING to them are judged as ever.
%%   4. THE BUS IS SHARED: exogenous change writes through caused/3,
%%      so planner inertia persists its marks, numval reads drifted
%%      values, numBound saturates deltas, and the causal chain
%%      grounds beats on exogenous marks with no chain.lp edit. The
%%      read-backs worldMoved/2 and happened/2 let the layers that must
%%      NOT credit the world's motion to the story (beatMoved,
%%      own_goal, the relevance floor) subtract it.
%%
%% A same-value boolean exo write is suppressed: re-asserting standing
%% truth is no write, so it neither severs chain provenance nor reads
%% as motion.
%%
%% KNOWN LIMIT: an eventSets that flips a ladder-ranked stance fluent
%% will read as stance motion to the pacing family (shiftN does not
%% know the writer). Numeric drift -- the common case -- is unaffected.
%%
%% Reads task facts (postcondition/4, numEffect/3, numAssign/3,
%% variable/1, numVariable/1), planner state (holds/3), core
%% (bounded). Needs no consts.

#defined drift/3.         % interface tables
#defined driftWhile/4.
#defined scheduledEvent/2.
#defined eventSets/3.
#defined eventAdds/3.
#defined postcondition/4. % the compiled task's effect table
#defined numEffect/3.     % the numeric planner layer, absent in a
#defined numAssign/3.     % boolean-only task
#defined numVariable/1.
#defined bounded/1.       % scenario-core.lp

%% ========================================================================
#program base.

% well-formedness, loud: a dynamic naming no compiled variable is an
% authoring error, not an inert row
:- drift(V,_,_),        not numVariable(V).
:- driftWhile(V,_,_,_), not numVariable(V).
:- driftWhile(_,_,_,W), not variable(W).
:- eventSets(_,V,_),    not variable(V).
:- eventSets(_,_,B),    B != true, B != false.
:- eventAdds(_,V,_), not numVariable(V).
:- drift(_,_,P),        P < 1.   % a cadence must be a cadence
:- driftWhile(_,_,P,_), P < 1.

%% ========================================================================
#program step(t).

% the beat's claim on a variable (the conflict guard): the occurring
% action's effect tables, boolean and numeric
beatWrote(V,t) :- occurs(A,t), postcondition(A,_,V,_).
beatWrote(V,t) :- occurs(A,t), numEffect(A,V,_).
beatWrote(V,t) :- occurs(A,t), numAssign(A,V,_).

% the schedule fires
happened(E,t) :- scheduledEvent(E,t).

%% ---- boolean exogenous writes -------------------------------------------
% beat wins; a same-value write is suppressed (no spurious provenance)
worldCaused(V, value(V,true), t)  :- happened(E,t), eventSets(E,V,true),
                                   not beatWrote(V,t),
                                   not holds(V, value(V,true), t-1).
worldCaused(V, value(V,false), t) :- happened(E,t), eventSets(E,V,false),
                                   not beatWrote(V,t),
                                   holds(V, value(V,true), t-1).
% two events writing V opposite ways in one step is an authoring error
:- worldCaused(V,Val1,t), worldCaused(V,Val2,t), Val1 != Val2.
caused(V,Val,t) :- worldCaused(V,Val,t).

%% ---- numeric exogenous writes -------------------------------------------
% what is due this step: drift on its cadence (R tags the row, so two
% rows of equal delta both count in the sum below)...
driftDue(V,uncond,D,t) :- drift(V,D,P), (t \ P) = 0.
driftDue(V,W,D,t)      :- driftWhile(V,D,P,W), (t \ P) = 0,
                          holds(W, value(W,true), t-1).
% ...plus scheduled events; beat wins over all of it
worldShiftDue(V,t) :- driftDue(V,_,_,t),                 not beatWrote(V,t).
worldShiftDue(V,t) :- happened(E,t), eventAdds(E,V,_), not beatWrote(V,t).
worldDelta(V,TD,t) :- worldShiftDue(V,t),
    TD = #sum{ D,R : driftDue(V,R,D,t) ;
               D,ev(E) : happened(E,t), eventAdds(E,V,D) }.

% ...onto the bus, saturating exactly as scenario-core's action deltas do
caused(V, value(V, X + TD), t) :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  not bounded(V).
caused(V, value(V, X + TD), t) :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  numBound(V, LB, UB),
                                  X + TD >= LB, X + TD <= UB.
caused(V, value(V, LB), t)     :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  numBound(V, LB, _), X + TD < LB.
caused(V, value(V, UB), t)     :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  numBound(V, _, UB), X + TD > UB.

%% ---- read-backs ---------------------------------------------------------
% every exogenous write, for the layers that must not credit the
% world's motion to the story
worldMoved(V,t) :- worldCaused(V,_,t).
worldMoved(V,t) :- worldDelta(V,TD,t), TD != 0.

% chain integration: an unbounded numeric exo write leaves a mark a
% later beat's numeric read can answer (the bounded case rides
% chain.lp's caused-based clause already)
wroteNumeric(V,t) :- worldDelta(V,TD,t), TD != 0, not bounded(V).

#show happened/2.
