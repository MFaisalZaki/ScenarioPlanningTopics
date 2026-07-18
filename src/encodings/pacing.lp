%% pacing.lp — the horizon is a window, not a quota.
%%
%% WHAT IT DOES: replaces the base encoding's exactly-one-action-per-
%% step rule (which the driver filters out of ASPPlanner's encoding
%% terms) with an at-most-one choice plus stop mechanics: a story may
%% end before the horizon. Fewer beats multiply fewer probabilities,
%% so the most plausible outcome often settles early — unless quiet
%% beats are priced (plausibility.lp).
%%
%% HOW: `occurs(A, t)` is the solver's one genuine choice; `acted(t)`
%% and `stopped(t)` project it. A stop is a commitment — the world
%% stays quiet to the window's edge, because "and then, after a
%% pause, things pick back up" is a longer story, not a shorter one.
%% Unless lulls are allowed (allowLulls, driver-emitted on long
%% horizons when quiet is priced): then a mid-story quiet beat is
%% just a slow week — each one priced (plausibility.lp's quietPrice),
%% and `stopped(t)` reads "quiet beat", not "story over" (the story's
%% end is its last event — soundness.lp's lull-aware ending rules).
%% What counts as a legitimate resting point is soundness.lp's
%% business (landmark endings); this file only supplies the
%% mechanics.
%%
%% REQUIRES: action/1 from the compiled task facts.
%% PROVIDES: acted/1 and stopped/1, read by nearly every other file.
%% Always active (no enabling fact); allowLulls relaxes the
%% commitment.

#defined allowLulls/0.

#program step(t).

% at most one event per beat; a beat with no event ends the story
{occurs(Action, t) : action(Action)} 1.

acted(t)   :- occurs(_, t).
stopped(t) :- not acted(t).

% a stop is a commitment: the world stays quiet to the window's edge —
% "and then, after a pause, things pick back up" is a longer story, not
% a shorter one. Under allowLulls the pause is legal — and priced
:- acted(t), stopped(t-1), not allowLulls.

% the empty story is not a scenario — and under lulls this same rule
% forbids a LEADING lull, which is pure symmetry breaking: a story
% that starts late is the same story at strictly higher cost
:- stopped(t), t == 1.
