%% minimize-surprise: the optimizing twin's objective.
%%
%% Loaded ONLY by SurpriseMinimizer, never in the harvesting stack —
%% optimizing likelihood is forecasting and collapses the spread of
%% futures the harvest exists to produce. Under this objective the
%% solver finds the least-surprising model compatible with the
%% assumptions it is given: pin a question to get its exact most-likely
%% story, pin a full behaviour signature to get the most plausible
%% TELLING of a future the harvest already found.
%%
%% The objective lives in the step part and accumulates per beat: a
%% base-part #minimize would ground before any step exists (base
%% grounds first in the joint call) and silently contribute nothing.
%%
%% Requires likelihood.lp (stepCost).

#program step(t).

#minimize { W, t : stepCost(t, W) }.
