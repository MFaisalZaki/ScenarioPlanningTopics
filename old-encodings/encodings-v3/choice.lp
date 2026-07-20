%% choice.lp -- pacing: the horizon is a window, not a quota.
%% Replaces the base encoding's exactly-one-action-per-step rule (the
%% driver filters it out of ASPPlanner's encoding terms, exactly as the
%% v1 pipeline does for pacing.lp) with an at-most-one choice plus stop
%% mechanics: a story may end before the horizon.

#program step(t).

{ occurs(A, t) : action(A) } 1.

acted(t)   :- occurs(_, t).
stopped(t) :- not acted(t).

% silence is absorbing: a quiet beat ends the story, so trajectories
% are prefixes -- no "pause and pick back up" tellings
:- acted(t), stopped(t-1), t > 1.

#program check(t).

% the empty story tells nothing (with silence absorbing, acted(1) is
% equivalent to length >= 1)
:- query(t), not acted(1).
