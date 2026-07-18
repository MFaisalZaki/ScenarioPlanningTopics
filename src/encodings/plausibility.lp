%% plausibility.lp — the news record prices every beat.
%%
%% WHAT IT DOES: turns "a sound story" into "the most plausible sound
%% story". The observed GDELT record enters as RAW COUNT facts
%% (observed/4, dumped by the driver straight from task.event_record
%% with country codes translated to task constants), and this file
%% derives the integer surprise weights itself: eventCost/4 is
%% -100 * log10 of each event class's smoothed share on each acting
%% pair (@surprise, below). Total surprise is MINIMIZED, so the
%% optimal model's cost IS the story's log-likelihood (probability =
%% 10^(-cost/100)) — nothing computes it in Python. A surpriseMax
%% floor (defaults.lp) prunes single beats wildly against the record.
%% Opt-in, quietCost/1 prices each beat the story leaves quiet:
%% stopping early is no longer free, busy windows extend the story,
%% and the probability reads P(events) * P(quiet rest).
%%
%% HOW: observable/3 (dumped from CAMEOScenarioGenerator.OBSERVABLE)
%% says how the news feed scores each action — its CAMEO root and its
%% kind: "dyadic" events score on the acting pair (mutualEvent/1
%% marks the undirected ones — both orientations count), "front"
%% events on the mobilizing country alone (any front), "pop_country"
%% and "country_pop" domestic events on the country of their
%% (group, country) / (country, group) pair, "solo" events on the
%% lone actor. pairN/pairTotal aggregate the raw counts; eventCost
%% keys mirror how events occur — the lifted action name and the
%% event's first two parameters (its only one, twice, for solo
%% events). At solve time costPair projects the pair the news feed
%% scores an event on; stepCost joins it with the weight table
%% through actionBase (soundness.lp), and a quiet beat contributes
%% quietCost when the fact is present. The #minimize here is
%% priority 0 — the bottom of the objective stack (breadth@2,
%% outcome pricing@1 sit above it when enabled).
%%
%% REQUIRES: eventName/actionBase from soundness.lp; acted/stopped
%% from pacing.lp; has/initialState from the compiled task facts;
%% surpriseMax/1 from defaults.lp; observed/observable/mutualEvent
%% facts from the driver.
%% ENABLED BY: observed/4 facts (dumped whenever a record exists);
%% quietCost/1 is the opt-in part (task.quiet_cost).

#script (python)
import math
from clingo.symbol import Number

def surprise(n, total, smooth):
    """The integer surprise weight of one observation against its
    record: -100 * log10 of the smoothed share (n+1)/(total+smooth)."""
    return Number(round(-100 * math.log10((n.number + 1)
                                          / (total.number + smooth.number))))
#end.

#program base.

#defined observed/4.
#defined observable/3.
#defined mutualEvent/1.
#defined surpriseMax/1.
#defined quietCost/1.

% inert without a record
hasRecord :- observed(_, _, _, _).

country(C) :- has(C, type("country")).

% each country's population group, read off the opening state
popOf(P, C) :- initialState(variable(("population_of", P, C)),
                            value(variable(("population_of", P, C)), true)).

% the raw counts, aggregated: each ordered pair's count on each scored
% root, and its total news volume (all roots)
root(R) :- observable(_, R, _).
pairN(A, B, R, N) :- hasRecord, country(A), country(B), root(R),
                     N = #sum { K : observed(A, B, R, K) }.
pairTotal(A, B, T) :- hasRecord, country(A), country(B),
                      T = #sum { K, R : observed(A, B, R, K) }.

% mutual events carry no direction: both orientations of the pair count
mutN(A, B, R, NF + NR)    :- pairN(A, B, R, NF), pairN(B, A, R, NR),
                             A != B.
mutTotal(A, B, TF + TR)   :- pairTotal(A, B, TF), pairTotal(B, A, TR),
                             A != B.

% the weight table, one entry per event class and acting pair (the
% smoothing constant 20 keeps never-observed classes finite)
eventCost(E, A, B, @surprise(N, T, 20)) :-
    observable(E, R, "dyadic"), not mutualEvent(E), A != B,
    pairN(A, B, R, N), pairTotal(A, B, T).
eventCost(E, A, B, @surprise(N, T, 20)) :-
    observable(E, R, "dyadic"), mutualEvent(E),
    mutN(A, B, R, N), mutTotal(A, B, T).
% a mobilization is scored domestic, on any front (the (C, C) key also
% covers the unary demobilize of older domains)
eventCost(E, C, F, @surprise(N, T, 20)) :-
    observable(E, R, "front"), country(F),
    pairN(C, C, R, N), pairTotal(C, C, T).
eventCost(E, P, C, @surprise(N, T, 20)) :-
    observable(E, R, "pop_country"), popOf(P, C),
    pairN(C, C, R, N), pairTotal(C, C, T).
eventCost(E, C, P, @surprise(N, T, 20)) :-
    observable(E, R, "country_pop"), popOf(P, C),
    pairN(C, C, R, N), pairTotal(C, C, T).
eventCost(E, C, C, @surprise(N, T, 20)) :-
    observable(E, R, "solo"),
    pairN(C, C, R, N), pairTotal(C, C, T).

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
