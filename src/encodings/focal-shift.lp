%% focal-shift: the story must move the focal country's standing.
%%
%% Inert without a focalCountry/1 fact (the driver emits one when
%% task.focal is set — main.py's --focal). With one, two jobs:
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
%%   country: the solve returns the most plausible sound story in which
%%   the focal country's relation to someone is different at the end.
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
%% Requires only the base encoding's vocabulary (initialState, holds,
%% query).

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

% the report, read off the model by the driver
#show shifted/4.
#show gained/3.
#show lost/3.

#program check(t).

% ...and where it stands when the window closes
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

% the countries the focal ladder ends shifted with
focalLadderMoved(B) :- shifted(A, B, _, _), focalCountry(A).
focalLadderMoved(A) :- shifted(A, B, _, _), focalCountry(B).

% opt-in: shift the focal ladder with as many countries as possible;
% this outranks the surprise minimum (outcome.lp, priority 0), which
% then picks the most plausible telling among the widest stories
#maximize { 1, C : focalLadderMoved(C), maximizeLadderShifts } @ 1.

% the focal country's standing with someone must be different at the end
focalMoved :- focalLadderMoved(_).
focalMoved :- gained(_, C, _), focalCountry(C).
focalMoved :- gained(_, _, C), focalCountry(C).
focalMoved :- lost(_, C, _), focalCountry(C).
focalMoved :- lost(_, _, C), focalCountry(C).

:- query(t), hasFocal, not focalMoved.
