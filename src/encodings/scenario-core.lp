%% scenario-core: the horizon is a window, not a quota.
%%
%% Loaded on top of aspplanner's sequential-horizon encoding with its
%% exactly-one-action-per-step rule FILTERED OUT (the driver removes it
%% from ASPPlanner.encoding_terms() when this file is in play). In its
%% place: at most one event per beat, and a story may end before the
%% horizon — professional scenarios run to a resting point of the
%% system, they do not pad to a fixed length. What counts as a resting
%% point is soundness.lp's business; this file only supplies the stop
%% mechanics.

#program step(t).

% at most one event per beat; a beat with no event ends the story
{occurs(Action, t) : action(Action)} 1.

acted(t)   :- occurs(_, t).
stopped(t) :- not acted(t).

% a stop is a commitment: the world stays quiet to the window's edge —
% "and then, after a pause, things pick back up" is a longer story, not
% a shorter one
:- acted(t), stopped(t-1).

% the empty story is not a scenario
:- stopped(t), t == 1.
