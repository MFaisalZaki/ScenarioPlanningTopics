%% defaults.lp — the standing run configuration, as facts.
%%
%% WHAT IT DOES: every solve asks the full question by default — the
%% solver ELECTS the focal country (electFocal), breadth outranks
%% plausibility (maximizeLadderShifts), all four narrative shapes
%% constrain the story, and the surprise floor stands. Encoding-level
%% configuration, so the product needs no flags; a focalCountry/1
%% fact added here would satisfy the election's exactly-one choice,
%% so naming beats electing.

electFocal.
maximizeLadderShifts.
shape("escalation").
shape("crisis_diplomacy").
shape("multi_theater").
shape("plot").

% the surprise floor: a beat whose smoothed observed share prices
% above this is out — prunes only event classes never observed on
% very heavily observed pairs (share < 1/1000)
surpriseMax(300).
