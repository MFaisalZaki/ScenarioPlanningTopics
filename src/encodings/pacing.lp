%% pacing.lp — the horizon is a window, not a quota.
%%
%% WHAT IT DOES: replaces the base encoding's exactly-one-action-per-
%% step rule (which the driver filters out of ASPPlanner's encoding
%% terms) with an at-most-one choice plus stop mechanics: a story may
%% end before the horizon — the window is how long the world gets,
%% not how long the story must be.
%%
%% HOW: `occurs(A, t)` is the solver's one genuine choice; `acted(t)`
%% and `stopped(t)` project it. A stop is a commitment — the world
%% stays quiet to the window's edge, because "and then, after a
%% pause, things pick back up" is a longer story, not a shorter one.
%% Unless lulls are allowed (allowLulls, driver-emitted on long
%% horizons): then a mid-story quiet beat is just a slow week, and
%% `stopped(t)` reads "quiet beat", not "story over" (the story's
%% end is its last event — soundness.lp's lull-aware ending rules).
%% What counts as a legitimate resting point is soundness.lp's
%% business (landmark endings); this file only supplies the
%% mechanics.
%%
%% THE TIGHTEST TELLING (tightestTelling — a standing default,
%% defaults.lp): with beats unpriced, any beat whose effect survives
%% to the report is self-justifying under shape("plot"), so nothing
%% stops the window filling with admissible padding. This objective
%% restores the discipline structurally: minimize the number of
%% acted beats at priority 1 — BELOW breadth (focal.lp, priority 2),
%% ABOVE irrationality (utility.lp, priority 0) — so the solver
%% tells the widest admissible story in the fewest beats: every beat
%% must buy breadth, satisfy a shape, or scaffold a beat that does.
%%
%% REQUIRES: action/1 from the compiled task facts.
%% PROVIDES: acted/1 and stopped/1, read by nearly every other file.
%% Always active (no enabling fact); allowLulls relaxes the
%% commitment; tightestTelling switches on the beat minimum.

#defined allowLulls/0.
#defined tightestTelling/0.

#program step(t).

% at most one event per beat; a beat with no event ends the story
{occurs(Action, t) : action(Action)} 1.

acted(t)   :- occurs(_, t).
stopped(t) :- not acted(t).

% a stop is a commitment: the world stays quiet to the window's edge —
% "and then, after a pause, things pick back up" is a longer story, not
% a shorter one. Under allowLulls the pause is legal
:- acted(t), stopped(t-1), not allowLulls.

% the empty story is not a scenario — and under lulls this same rule
% forbids a LEADING lull, which is pure symmetry breaking: a story
% that starts late is the same story told later
:- stopped(t), t == 1.

% the tightest telling: among the widest admissible stories (breadth,
% priority 2), the one with the fewest beats — padding that buys no
% breadth and serves no shape drops out
#minimize { 1@1, t : acted(t), tightestTelling }.
