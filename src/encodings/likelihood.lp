%% likelihood: the observed record as a surprise floor.
%%
%% The driver compiles the GDELT event record into eventCost/4 facts —
%% the integer surprise (-100 * log10 of the smoothed share) of each
%% event class on each acting pair, the exact numbers
%% Scenario.probability() multiplies. This file makes them visible to
%% the solver, for one purpose only: a FLOOR, never an objective.
%% Maximizing likelihood would be forecasting — every model would
%% gravitate to the most-reported strand repeating itself, the
%% trajectory-axis version of tunnel vision. The floor instead prunes
%% only the absurd tail: no single beat may be wildly against the
%% observed record (surpriseMax, supplied by the driver; beats on
%% never-observed classes over very heavily observed pairs die here,
%% ordinary rare-but-conceivable beats survive).
%%
%% stepCost/2 is #shown so drivers can read a story's exact solver-side
%% surprise, and minimize-surprise.lp (the optimizing twin, loaded only
%% by SurpriseMinimizer) turns it into an objective for the two safe
%% optimization uses: the most plausible telling of an already-found
%% behaviour class, and the exact most-likely story of one question.
%%
%% Inert without eventCost facts (a task parsed straight from PDDL).
%% Requires scenario-core.lp and soundness.lp (eventName, actionBase).

#program base.

#defined eventCost/4.
#defined surpriseMax/1.
#show stepCost/2.

#program step(t).

% the pair the news feed scores this event on: its first two
% parameters, or its only one twice (demobilize, recover)
costPair(t, A, A) :- occurs(action((_, A)), t).
costPair(t, A, B) :- occurs(action((_, A, B)), t).
costPair(t, A, B) :- occurs(action((_, A, B, _)), t).
costPair(t, A, B) :- occurs(action((_, A, B, _, _)), t).

stepCost(t, W) :- eventName(t, N), actionBase(N, B), costPair(t, A, C),
                  eventCost(B, A, C, W).

% the floor: no beat may be wildly against the observed record
:- stepCost(t, W), surpriseMax(M), W > M.
