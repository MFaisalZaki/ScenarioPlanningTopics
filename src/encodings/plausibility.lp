%% plausibility.lp — the news record prices every beat.
%%
%% WHAT IT DOES: turns "a sound story" into "the most plausible sound
%% story". The observed GDELT record enters as RAW COUNT facts
%% (observed/4, dumped by the driver straight from task.event_record
%% with country codes translated to task constants), and this file
%% derives the integer surprise weights itself. Without priors,
%% eventCost/4 is -100 * log10 of each event class's smoothed share
%% on each acting pair (@surprise, below). With the historical base
%% rates (rootPrior/4, dumped dense from task.prior_record — 26
%% weeks of archive by default), pricing goes CONDITIONAL:
%% eventCost/5 blends the week's pair evidence toward
%% P(root next window | the dyad's ladder level), and each beat is
%% priced against the level its pair held AT THE PREVIOUS BEAT
%% (pairLevelAt) — an attack from neutral prices by the archive's
%% neutral row, the same attack after two escalating beats by the
%% hostile row, so escalation mid-story reprices everything after it
%% and the solver reasons about that. Total surprise is MINIMIZED,
%% so the optimal model's cost IS the story's log-likelihood
%% (probability = 10^(-cost/100)) — nothing computes it in Python.
%% A surpriseMax floor (defaults.lp) prunes single beats wildly
%% against the record. Quiet beats are priced by quietPrice —
%% derived from the archive's quiet share (quietCount/2), or
%% overridden by an explicit quietCost/1 fact — so stopping early
%% (or pausing mid-story, under allowLulls) is not free and the
%% probability reads P(events) * P(quiet beats).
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
%% events) plus, under priors, the conditioning level. The no-dyad
%% kinds condition on the distinguished level "any" (the archive's
%% domestic pool): their weekly evidence is domestic, so their prior
%% is too. The prior share of root R at level L is (K+1)/(M+RC) —
%% RC the number of scored roots — and @blend shrinks the pair
%% evidence toward it with equivalent sample size ess (10 events;
%% priorEss/1 overrides): share = (N + ess*p0) / (T + ess). At solve
%% time costPair projects the pair the news feed scores an event on;
%% stepCost joins it with the weight table through actionBase
%% (soundness.lp) — and, under priors, through the pair's level at
%% beat t-1 (scoredLevel). Under priors every event beat must find a
%% price: a prior table missing a root, or a domain without ladder
%% fluents, admits no story rather than telling free beats. The
%% #minimize here is priority 0 — the bottom of the objective stack
%% (outcome pricing@1 sits above when enabled; focal.lp's
%% breadthBonus trades at THIS level).
%%
%% REQUIRES: eventName/actionBase from soundness.lp; acted/stopped
%% from pacing.lp (whose allowLulls needs the quiet price this file
%% derives); has/initialState/holds from the compiled task facts;
%% ladder/1 from report.lp; surpriseMax/1 from defaults.lp;
%% observed/observable/mutualEvent/rootPrior/quietCount facts from
%% the driver.
%% ENABLED BY: observed/4 facts (dumped whenever a record exists);
%% rootPrior/4 facts switch on the conditional pricing (and price
%% even a silent pair); quietCost/1 overrides the derived quiet
%% price.

#script (python)
import math
from clingo.symbol import Number

def surprise(n, total, smooth):
    """The integer surprise weight of one observation against its
    record: -100 * log10 of the smoothed share (n+1)/(total+smooth)."""
    return Number(round(-100 * math.log10((n.number + 1)
                                          / (total.number + smooth.number))))

def blend(n, total, k, m, roots, ess):
    """-100 * log10 of the prior-blended share: the window's pair
    evidence n/total shrunk toward the (root, level) prior share
    p0 = (k+1)/(m+roots) with equivalent sample size ess. p0 floors
    at 1e-5, so a pure-prior beat never prices beyond 500 —
    rare-but-forced moves stay admissible (defaults.lp's floor is
    500 under priors); only pair evidence actively against a move
    can prune it."""
    p0 = max((k.number + 1) / (m.number + roots.number), 1e-5)
    share = (n.number + ess.number * p0) / (total.number + ess.number)
    return Number(round(-100 * math.log10(share)))
#end.

#program base.

#defined observed/4.
#defined observable/3.
#defined mutualEvent/1.
#defined surpriseMax/1.
#defined quietCost/1.
#defined quietCount/2.
#defined rootPrior/4.
#defined priorEss/1.

% inert without a record — and priors price on their own: raising the
% record gate makes the pair evidence ground as zero counts
hasRecord :- observed(_, _, _, _).
hasPriors :- rootPrior(_, _, _, _).
hasRecord :- hasPriors.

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

% --- the bare weight table (no priors) ----------------------------------
% one entry per event class and acting pair; the smoothing constant 20
% keeps never-observed classes finite

eventCost(E, A, B, @surprise(N, T, 20)) :- not hasPriors,
    observable(E, R, "dyadic"), not mutualEvent(E), A != B,
    pairN(A, B, R, N), pairTotal(A, B, T).
eventCost(E, A, B, @surprise(N, T, 20)) :- not hasPriors,
    observable(E, R, "dyadic"), mutualEvent(E),
    mutN(A, B, R, N), mutTotal(A, B, T).
% a mobilization is scored domestic, on any front (the (C, C) key also
% covers the unary demobilize of older domains)
eventCost(E, C, F, @surprise(N, T, 20)) :- not hasPriors,
    observable(E, R, "front"), country(F),
    pairN(C, C, R, N), pairTotal(C, C, T).
eventCost(E, P, C, @surprise(N, T, 20)) :- not hasPriors,
    observable(E, R, "pop_country"), popOf(P, C),
    pairN(C, C, R, N), pairTotal(C, C, T).
eventCost(E, C, P, @surprise(N, T, 20)) :- not hasPriors,
    observable(E, R, "country_pop"), popOf(P, C),
    pairN(C, C, R, N), pairTotal(C, C, T).
eventCost(E, C, C, @surprise(N, T, 20)) :- not hasPriors,
    observable(E, R, "solo"),
    pairN(C, C, R, N), pairTotal(C, C, T).

% --- the leveled weight table (priors) ----------------------------------

% the equivalent sample size of the prior — how much this-week
% evidence it takes to outvote history; a priorEss/1 fact overrides
essGiven :- priorEss(_).
ess(A) :- priorEss(A).
ess(10) :- hasPriors, not essGiven.

% the prior's own smoothing constant: how many distinct roots the
% prior table scores (read off the table itself)
rootCount(RC) :- hasPriors, RC = #count { R : rootPrior(R, _, _, _) }.

% one entry per event class, ordered acting pair AND ladder level —
% the level column joins at solve time against where the pair stands
% at beat t-1
eventCost(E, A, B, L, @blend(N, T, K, M, RC, ESS)) :-
    observable(E, R, "dyadic"), not mutualEvent(E), A != B,
    pairN(A, B, R, N), pairTotal(A, B, T), ladder(L),
    rootPrior(R, L, K, M), rootCount(RC), ess(ESS).
eventCost(E, A, B, L, @blend(N, T, K, M, RC, ESS)) :-
    observable(E, R, "dyadic"), mutualEvent(E),
    mutN(A, B, R, N), mutTotal(A, B, T), ladder(L),
    rootPrior(R, L, K, M), rootCount(RC), ess(ESS).
% the no-dyad kinds carry no ladder level: they price against the
% archive's domestic pool, keyed on the distinguished level "any"
% (no ladder name collides) — same evidence base, same conditioning
eventCost(E, C, F, "any", @blend(N, T, K, M, RC, ESS)) :-
    observable(E, R, "front"), country(F),
    pairN(C, C, R, N), pairTotal(C, C, T),
    rootPrior(R, "any", K, M), rootCount(RC), ess(ESS).
eventCost(E, P, C, "any", @blend(N, T, K, M, RC, ESS)) :-
    observable(E, R, "pop_country"), popOf(P, C),
    pairN(C, C, R, N), pairTotal(C, C, T),
    rootPrior(R, "any", K, M), rootCount(RC), ess(ESS).
eventCost(E, C, P, "any", @blend(N, T, K, M, RC, ESS)) :-
    observable(E, R, "country_pop"), popOf(P, C),
    pairN(C, C, R, N), pairTotal(C, C, T),
    rootPrior(R, "any", K, M), rootCount(RC), ess(ESS).
eventCost(E, C, C, "any", @blend(N, T, K, M, RC, ESS)) :-
    observable(E, R, "solo"),
    pairN(C, C, R, N), pairTotal(C, C, T),
    rootPrior(R, "any", K, M), rootCount(RC), ess(ESS).

% where every dyad stands, per beat, canonical order — pricing's own
% ungated reader (shapes.lp's levelAt is gated on hasShape; pricing
% must not depend on shapes being asked). ladder/1 is report.lp
% vocabulary; the files always load together
pairLevelAt(A, B, L, 0) :- hasPriors, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), 0).

% --- the quiet price ----------------------------------------------------

% derived from the archive like every other price: -100 * log10 of
% the smoothed share of dyad-windows that stayed silent (two
% outcomes — quiet or not — so smoothing 2, the tie convention of
% outcome-pricing.lp). An explicit quietCost/1 fact overrides; the
% two-layer split keeps the override acyclic
quietCostGiven :- quietCost(_).
quietPrice(L)  :- quietCost(L).
quietPrice(@surprise(Q, W, 2)) :- quietCount(Q, W), not quietCostGiven.

% lulls need a price: free interior quiet would be costless story
% stretching — no price, no pauses
quietPriced :- quietPrice(_).
:- allowLulls, not quietPriced.

#program step(t).

% the pair the news feed scores this event on: its first two
% parameters, or its only one twice (demobilize, recover)
costPair(t, A, A) :- occurs(action((_, A)), t).
costPair(t, A, B) :- occurs(action((_, A, B)), t).
costPair(t, A, B) :- occurs(action((_, A, B, _)), t).
costPair(t, A, B) :- occurs(action((_, A, B, _, _)), t).

% the bare join (eventCost/4 is empty under priors)
stepCost(t, W) :- eventName(t, N), actionBase(N, B), costPair(t, A, C),
                  eventCost(B, A, C, W).

% the leveled join: the scored pair's level AT BEAT t-1 — escalation
% mid-story reprices later beats. costPair is in action-parameter
% order, canonicalized for the lookup; a dyadic event only has
% leveled rows and a domestic/front/solo event only an "any" row, so
% each beat finds exactly one price
pairLevelAt(A, B, L, t) :- hasPriors, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), t).
scoredLevel(t, L) :- costPair(t, A, B), A < B, pairLevelAt(A, B, L, t-1).
scoredLevel(t, L) :- costPair(t, A, B), B < A, pairLevelAt(B, A, L, t-1).

stepCost(t, W) :- eventName(t, N), actionBase(N, B), costPair(t, A, C),
                  scoredLevel(t, L), eventCost(B, A, C, L, W).
stepCost(t, W) :- eventName(t, N), actionBase(N, B), costPair(t, A, C),
                  eventCost(B, A, C, "any", W).

% under priors every event beat must find a price: a domain without
% ladder fluents, or a prior table missing a root, fails LOUDLY
% (admits no story) rather than telling free beats
priced(t) :- stepCost(t, _), acted(t).
:- hasPriors, acted(t), not priced(t).

% pricing time: a quiet beat is an event too — "nothing reportable
% happened" — and costs the quiet price, whether it ends the story
% or (under allowLulls) pauses it: the probability reads
% P(events) * P(quiet beats)
stepCost(t, L) :- stopped(t), quietPrice(L).

% no event beat may be wildly against the observed record (the floor
% prunes events only, never the priced quiet)
:- stepCost(t, W), surpriseMax(M), W > M, acted(t).

% the most plausible story wins
#minimize { W, t : stepCost(t, W) }.
