%% plausibility.lp — the news record prices every beat.
%%
%% WHAT IT DOES: turns "a sound story" into "the most plausible sound
%% story". The observed GDELT record enters as integer surprise
%% weights (eventCost/4: -100 * log10 of each event class's smoothed
%% share on each acting pair, compiled by the driver); total surprise
%% is MINIMIZED, so the optimal model's cost IS the story's
%% log-likelihood (probability = 10^(-cost/100)) — nothing recomputes
%% it in Python. A surpriseMax floor prunes single beats wildly
%% against the record. Opt-in, quietCost/1 prices each beat the story
%% leaves quiet: stopping early is no longer free, busy windows extend
%% the story, and the probability reads P(events) * P(quiet rest).
%%
%% HOW: costPair projects the pair the news feed scores an event on
%% (its first two parameters, or its only one twice for solo events);
%% stepCost joins it with the weight table through actionBase
%% (soundness.lp), and a quiet beat contributes quietCost when the
%% fact is present. The #minimize here is priority 0 — the bottom of
%% the objective stack (breadth@2, outcome pricing@1 sit above it
%% when enabled).
%%
%% REQUIRES: eventName/actionBase from soundness.lp; acted/stopped
%% from pacing.lp; eventCost/4 + surpriseMax/1 facts from the driver.
%% ENABLED BY: eventCost facts (always emitted when a record exists);
%% quietCost/1 is the opt-in part (task.quiet_cost).

#program base.

#defined eventCost/4.
#defined surpriseMax/1.
#defined quietCost/1.

#program step(t).

% the pair the news feed scores this event on: its first two
% parameters, or its only one twice (demobilize, recover)
costPair(t, A, A) :- occurs(action((_, A)), t).
costPair(t, A, B) :- occurs(action((_, A, B)), t).
costPair(t, A, B) :- occurs(action((_, A, B, _)), t).
costPair(t, A, B) :- occurs(action((_, A, B, _, _)), t).

stepCost(t, W) :- eventName(t, N), actionBase(N, B), costPair(t, A, C),
                  eventCost(B, A, C, W).

% pricing time (opt-in): a quiet beat is an event too — "nothing
% reportable happened" — and costs quietCost, so a story that settles
% early buys its remaining quiet and the probability reads
% P(events) * P(quiet rest of the window)
stepCost(t, L) :- stopped(t), quietCost(L).

% no event beat may be wildly against the observed record (the floor
% prunes events only, never the priced quiet)
:- stepCost(t, W), surpriseMax(M), W > M, acted(t).

% the most plausible story wins
#minimize { W, t : stepCost(t, W) }.
