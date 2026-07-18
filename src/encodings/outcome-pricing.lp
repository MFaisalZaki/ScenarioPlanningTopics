%% outcome-pricing.lp — the weekly outcome, priced by measured
%% transitions.
%%
%% WHAT IT DOES: with transition-frequency facts (estimated from
%% GDELT history by GdeltGrounder.transitions and compiled by the
%% driver from task.transition_record), every dyad's NET weekly
%% outcome — its ladder transition, persistence included, and each
%% symmetric tie kept/lost/gained/none — is priced at -100*log10 of
%% its measured probability and MINIMIZED at priority 1, above the
%% beat-level surprise (plausibility.lp, priority 0): the solver
%% first picks the most probable weekly outcome the world model can
%% realize, then the most plausible telling of it. The driver then
%% decodes Scenario.probability from THIS level — the probability
%% becomes the weekly outcome's, with the telling's cost riding along
%% one level down (Scenario.telling_surprise).
%%
%% HOW: the outcome is read off the same initLevel/endLevel and
%% initTie/endTie atoms the report derives (the facts imply the
%% report gate), so "the outcome" is by construction identical to
%% what "What changed:" prints. Directed ties (sanctions, aid,
%% mobilized) are curated or posture-derived rather than
%% classifier-observed, so they carry no transition price.
%%
%% REQUIRES: report.lp's vocabulary and init*/end* atoms.
%% ENABLED BY: transitionCost/3 (+ tieChangeCost/3) facts —
%% task.transition_record (backtest.py --transitions); inert without
%% them.

#program base.

#defined transitionCost/3.
#defined tieChangeCost/3.

hasOutcomePricing :- transitionCost(_, _, _).
hasReport :- hasOutcomePricing.

% every dyad, bound from the opening ladder (exactly one level holds
% per dyad by the domain invariant)
dyad(A, B) :- initLevel(A, B, _).

#program check(t).

% each dyad's ladder outcome: where it opened -> where it closed
outcomeCost("ladder", A, B, W) :- initLevel(A, B, From), endLevel(A, B, To),
                                  transitionCost(From, To, W).

% each dyad's symmetric-tie outcome (directed ties are unpriced)
tieOutcome(R, A, B, "kept")   :- dyad(A, B), symTie(R),
                                 initTie(R, A, B), endTie(R, A, B).
tieOutcome(R, A, B, "lost")   :- dyad(A, B), symTie(R),
                                 initTie(R, A, B), not endTie(R, A, B).
tieOutcome(R, A, B, "gained") :- dyad(A, B), symTie(R),
                                 not initTie(R, A, B), endTie(R, A, B).
tieOutcome(R, A, B, "none")   :- dyad(A, B), symTie(R),
                                 not initTie(R, A, B), not endTie(R, A, B).
outcomeCost(R, A, B, W) :- tieOutcome(R, A, B, C), tieChangeCost(R, C, W).

% the weekly outcome's probability outranks the telling's
#minimize { W@1, K, A, B : outcomeCost(K, A, B, W) }.
