%% defaults.lp — the standing run configuration, as facts.
%%
%% WHAT IT DOES: every solve asks the full question by default — the
%% solver ELECTS the focal country (electFocal), breadth trades
%% against plausibility at a fixed rate (breadthBonus — each extra
%% country the focal ladder ends shifted with earns 50 surprise
%% back, ~x3 of probability: wide weeks win only when the record
%% supports the widening; the legacy lexicographic
%% maximizeLadderShifts fact, set here or by a test, still outranks
%% everything and disables the bonus), all four narrative shapes
%% constrain the story, and the surprise floor stands. Encoding-level
%% configuration, so the product needs no flags; a focalCountry/1
%% fact added here would satisfy the election's exactly-one choice,
%% so naming beats electing.

electFocal.
breadthBonus(50).
shape("escalation").
shape("crisis_diplomacy").
shape("multi_theater").
shape("plot").

% the surprise floor: a beat whose smoothed share prices above this
% is out. 300 against a bare weekly record (prunes only event classes
% never observed on very heavily observed pairs — share < 1/1000);
% one notch looser under informed priors, whose honest tails run
% deeper — an attack-from-neutral base rate prices ~400 and must
% survive. @blend floors the prior share at 1e-5 (= 500), so under
% priors the floor prunes only blends the week's pair evidence
% actively contradicts. (Conditional rules, not facts: the
% constraint fires per surpriseMax fact, so the TIGHTEST bound
% always wins — a second fact could only tighten, never relax)
surpriseMax(300) :- not hasPriors.
surpriseMax(500) :- hasPriors.
