%% focal-shift: the story must move the focal country's standing.
%%
%% Inert without a focalCountry/1 fact (the driver emits one when
%% task.focal is set — main.py's --focal). With one, four jobs:
%%
%%   REPORT — where every dynamic dyadic relation STANDS at the story's
%%   end against the opening state, net of reversals: ladder shifts
%%   (shifted/4 — neutral/tense/hostile/in_conflict, exactly one level
%%   per dyad by the domain invariant) and ties gained or lost
%%   (gained/3, lost/3 — partners, talks, sanctions, aid). The atoms
%%   are #shown; the driver reads them off the model as
%%   Scenario.changes.
%%
%%   CONSTRAINT — at least one of those changes involves the focal
%%   country: the solve returns a sound story in which the focal
%%   country's relation to someone is different at the end.
%%
%%   JUSTIFICATION — every beat earns its place: an event is justified
%%   if a write of its still stands as part of a net focal change when
%%   the window closes, or if a later justified event read a fact it
%%   wrote (or leaned on a resource it moved). Relevance is structural,
%%   not an accident of the objective — the observed record can price
%%   a beat at nearly nothing, and an unpriced free-rider is still out.
%%   The surprise #minimize (outcome.lp) stays underneath as the
%%   tie-breaker picking the most plausible telling among the justified
%%   stories, and the goal defines done: a focal story may rest on any
%%   justified beat (outcome.lp gates its landmark endings on the
%%   focal's absence).
%%
%%   OBJECTIVE (opt-in) — a maximizeLadderShifts fact (main.py's
%%   --maximize-shifts) puts the BREADTH of the focal country's ladder
%%   movement above plausibility: maximize how many countries the focal
%%   ladder ends shifted with (priority 1), and among the widest
%%   stories let the surprise minimum (priority 0) pick the telling.
%%
%% Symmetric relations (the ladder, partners, talks) are maintained in
%% both directions by every action and initialised both ways, so one
%% canonical reading (A < B) is the whole story; sanctions and aid keep
%% their direction. A story that settles early keeps its final state to
%% the horizon by inertia, so reading the end at query(t) is exact —
%% and a change made mid-story and undone by the end is no change.
%%
%% Requires the base encoding's vocabulary (initialState, holds, query,
%% caused, precondition, numPrecondition, numEffect, numAssign) and
%% scenario-core's acted/1.

#program base.

#defined focalCountry/1.
#defined maximizeLadderShifts/0.
hasFocal :- focalCountry(_).

% the dynamic dyadic vocabulary: the security ladder (exactly one
% level holds per dyad), the symmetric ties, and the directed ties
ladder("neutral"). ladder("tense"). ladder("hostile"). ladder("in_conflict").
symTie("partners"). symTie("talks").
dirTie("sanctions"). dirTie("aid").

% where every dyad stands as the story opens
initLevel(A, B, L) :- hasFocal, ladder(L), A < B,
    initialState(variable((L, A, B)), value(variable((L, A, B)), true)).
initTie(R, A, B)   :- hasFocal, symTie(R), A < B,
    initialState(variable((R, A, B)), value(variable((R, A, B)), true)).
initTie(R, A, B)   :- hasFocal, dirTie(R),
    initialState(variable((R, A, B)), value(variable((R, A, B)), true)).

% the numeric fluents each action reads (either comparison side)
numReads(A, V) :- hasFocal, numPrecondition(A, _, expr(V, _), _), V != none.
numReads(A, V) :- hasFocal, numPrecondition(A, _, _, expr(V, _)), V != none.

% the report, read off the model by the driver
#show shifted/4.
#show gained/3.
#show lost/3.

#program step(t).

% the surviving write: T1 wrote (V, Val) and nothing has touched V
% since — as of t, T1's mark still stands
causedAny(V, t) :- caused(V, _, t), hasFocal, not numVariable(V).
writer(V, Val, t, t) :- caused(V, Val, t), hasFocal, not numVariable(V).
writer(V, Val, T1, t) :- writer(V, Val, T1, t-1), not causedAny(V, t).

% causal link: the event at t reads a fact whose standing writer is T1,
% or leans on a resource an earlier event moved
supports(T1, t) :- occurs(A, t), precondition(A, V, Val),
                   writer(V, Val, T1, t-1).
supports(T1, t) :- occurs(A, t), numReads(A, V), numWrote(V, T1), T1 < t.

numWrote(V, t) :- hasFocal, occurs(A, t), numEffect(A, V, D), D != 0.
numWrote(V, t) :- hasFocal, occurs(A, t), numAssign(A, V, _).

#program check(t).

% ...and where every dyad stands when the window closes
endLevel(A, B, L) :- query(t), hasFocal, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), t).
endTie(R, A, B)   :- query(t), hasFocal, symTie(R), A < B,
    holds(variable((R, A, B)), value(variable((R, A, B)), true), t).
endTie(R, A, B)   :- query(t), hasFocal, dirTie(R),
    holds(variable((R, A, B)), value(variable((R, A, B)), true), t).

% the net changes: each dyad's ladder shift over the story, and the
% ties it forged or cut
shifted(A, B, From, To) :- initLevel(A, B, From), endLevel(A, B, To),
                           From != To.
gained(R, A, B) :- endTie(R, A, B), not initTie(R, A, B).
lost(R, A, B)   :- query(t), hasFocal, initTie(R, A, B),
                   not endTie(R, A, B).

% which net changes involve the focal country
focalShift(A, B, To) :- shifted(A, B, _, To), focalCountry(A).
focalShift(A, B, To) :- shifted(A, B, _, To), focalCountry(B).
focalGain(R, A, B)   :- gained(R, A, B), focalCountry(A).
focalGain(R, A, B)   :- gained(R, A, B), focalCountry(B).
focalLoss(R, A, B)   :- lost(R, A, B), focalCountry(A).
focalLoss(R, A, B)   :- lost(R, A, B), focalCountry(B).

% the countries the focal ladder ends shifted with
focalLadderMoved(B) :- focalShift(A, B, _), focalCountry(A).
focalLadderMoved(A) :- focalShift(A, B, _), focalCountry(B).

% opt-in: shift the focal ladder with as many countries as possible;
% this outranks the surprise minimum (outcome.lp, priority 0), which
% then picks the most plausible telling among the widest stories
#maximize { 1@1, C : focalLadderMoved(C), maximizeLadderShifts }.

% the focal country's standing with someone must be different at the end
focalMoved :- focalLadderMoved(_).
focalMoved :- focalGain(_, _, _).
focalMoved :- focalLoss(_, _, _).
:- query(t), hasFocal, not focalMoved.

% the goal marks: the end-state values that realize a net focal change
% (every mark has a writer — a net change is a departure from the
% opening state, so some event wrote its final value)
goalMark(variable((L, A, B)), value(variable((L, A, B)), true))  :- focalShift(A, B, L).
goalMark(variable((L, B, A)), value(variable((L, B, A)), true))  :- focalShift(A, B, L).
goalMark(variable((R, A, B)), value(variable((R, A, B)), true))  :- focalGain(R, A, B).
goalMark(variable((R, B, A)), value(variable((R, B, A)), true))  :- focalGain(R, A, B), symTie(R).
goalMark(variable((R, A, B)), value(variable((R, A, B)), false)) :- focalLoss(R, A, B).
goalMark(variable((R, B, A)), value(variable((R, B, A)), false)) :- focalLoss(R, A, B), symTie(R).

% justification: a beat whose surviving write is part of the answer,
% or one a later justified beat read from
justified(T)  :- query(t), writer(V, Val, T, t), goalMark(V, Val).
justified(T1) :- supports(T1, T2), justified(T2).

% every beat earns its place
:- query(t), hasFocal, acted(T), not justified(T).
