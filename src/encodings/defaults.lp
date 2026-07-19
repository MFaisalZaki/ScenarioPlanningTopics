%% defaults.lp — the standing run configuration, as facts.
%%
%% WHAT IT DOES: every solve asks the full question by default — the
%% solver ELECTS the focal country (electFocal), the story shifts
%% the focal ladder with as many countries as the world admits
%% (maximizeLadderShifts — breadth, lexicographic, the top of the
%% stack), told in as few beats as carry it (tightestTelling —
%% priority 1: every beat buys breadth, satisfies a shape, or
%% scaffolds one that does), all four narrative shapes constrain
%% the story, and the realism floors stand. The engine generates a
%% REALISTIC scenario and deliberately attaches no probability to
%% it: the record and the archive gate what any beat may tell
%% (realism.lp's envelope), and structure — breadth, tightness,
%% shapes, justification — picks the story among the admissible.
%% Encoding-level configuration, so the product needs no flags; a
%% focalCountry/1 fact added here would satisfy the election's
%% exactly-one choice, so naming beats electing.

electFocal.
maximizeLadderShifts.
tightestTelling.
% shape("escalation").
% shape("crisis_diplomacy").
shape("multi_theater").
shape("plot").

% the realism floor: a beat whose smoothed share prices above this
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

% the pair-history floor: a beat whose class the acting pair's own
% archive record refutes is out. At 200 with smoothing 50 (the
% gate's own constant), a pair needs ~120 reported events before
% absence starts to convict, one or two stray codings on a deep
% record do not acquit (2 of 400 still prunes), and ~1.5% of the
% pair's reporting does. Same conditional-rule idiom as above: the
% tightest bound wins
pairFloor(200) :- hasPairHist.
