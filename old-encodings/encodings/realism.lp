%% realism.lp — the news record admits every beat.
%%
%% WHAT IT DOES: keeps the story inside the envelope of what the
%% window's news (and, with priors, the archive) could support — as
%% a HARD GATE, not an objective. The engine deliberately claims no
%% probability for the scenario it tells: nothing here is minimized,
%% no cost is decoded, and which admissible story is told is the
%% standing question's business (focal.lp's breadth, shapes.lp's
%% constraints). What this file does is compute each beat's SURPRISE
%% against the record and prune any beat wildly against it — the
%% surpriseMax floor (defaults.lp) is the whole verdict: a beat
%% priced above the floor is out, everything under it is equally
%% admissible.
%%
%% The observed GDELT record enters as RAW COUNT facts (observed/4,
%% dumped by the driver straight from task.event_record with country
%% codes translated to task constants), and this file derives the
%% integer surprise weights itself. Without priors, eventCost/4 is
%% -100 * log10 of each event class's smoothed share on each acting
%% pair (@surprise, below). With the historical base rates
%% (rootPrior/4, dumped dense from task.prior_record — 26 weeks of
%% archive by default), the envelope goes CONDITIONAL: eventCost/5
%% blends the week's pair evidence toward P(root next window | the
%% dyad's ladder level), and each beat is judged against the level
%% its pair held AT THE PREVIOUS BEAT (pairLevelAt) — an attack from
%% neutral is judged by the archive's neutral row, the same attack
%% after two escalating beats by the hostile row, so escalation
%% mid-story widens what later beats may tell: war is admissible
%% exactly where the story has earned it.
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
%% fluents, admits no story rather than telling ungated beats.
%%
%% A second, independent verdict rides alongside: the PAIR-HISTORY
%% GATE. The level rows are pair-blind — they say how often tense
%% dyads in general get threatened, never that THIS pair does not
%% do that — so pairPrior/4 + pairVolume/3 (each directed pair's own
%% class record across the archive walk, anchor window included)
%% feed pairHistCost, and a class essentially absent from a
%% well-reported pair's history is pruned at the pairFloor
%% (defaults.lp), however cheap its level row. Thin pairs are
%% innocent by smoothing; this week's own reports count in a class's
%% favor because the walk includes the window.
%%
%% And a third: the JOINT ENVELOPE. Both verdicts above judge each
%% beat ALONE, so a story of beats each just under the floor passes
%% while being jointly wild. beatSurplus prices every told beat's
%% excess over a baseline (surpriseBase, defaults.lp) and the story's
%% total excess may not top the slack (surpriseSlack): one beat at
%% the very floor still fits alone, a pile-up of near-floor beats
%% does not. Still a gate, not an objective — the surplus sum is
%% never minimized, and which admissible story is told stays the
%% standing question's business.
%%
%% REQUIRES: eventName/actionBase from soundness.lp; acted from
%% pacing.lp; has/initialState/holds from the compiled task facts;
%% ladder/1 from report.lp; surpriseMax/1 and pairFloor/1 from
%% defaults.lp (without them the envelope is derived but gates
%% nothing).
%% PROVIDES: costPair/3 — the pair the news feed scores each beat on
%% — read by shapes.lp (multi_theater) and utility.lp (the
%% initiator convention); beatCost/2, each told beat's price,
%% #shown so a told story explains where its surprise sits.
%% ENABLED BY: observed/4 facts (dumped whenever a record exists);
%% rootPrior/4 facts switch on the conditional envelope (and judge
%% even a silent pair); pairPrior/4 + pairVolume/3 switch on the
%% pair-history gate.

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
#defined surpriseBase/1.
#defined surpriseSlack/1.
#defined rootPrior/4.
#defined priorEss/1.
#defined pairPrior/4.
#defined pairVolume/3.
#defined pairFloor/1.
#defined rootFloor/2.
#defined histMin/3.

% inert without a record — and priors judge on their own: raising the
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

% --- the pair-history gate ----------------------------------------------
% the level rows above are PAIR-BLIND: they say how often tense
% dyads in general get threatened, never that THIS pair does not do
% that — so a globally common class can land on a pair whose own
% record refutes it (China threatening Iran). The pair's directed
% class record (pairPrior/4 + pairVolume/3, walked with the anchor
% window included so this week's own news counts in its favor)
% closes that: a class essentially absent from a well-reported
% pair's history is out, however cheap its level row. Smoothing 50
% keeps thin pairs innocent — with little record there is nothing to
% refute — and one or two stray codings on a deep record do not
% rescue a class (2 of 400 still prunes at the standing floor);
% mutual classes pool both orientations, like the weekly table

hasPairHist :- pairPrior(_, _, _, _).

histN(A, B, R, K) :- pairPrior(A, B, R, K).
histT(A, B, M)    :- pairVolume(A, B, M).
mutHistN(A, B, R, KF + KR) :- histN(A, B, R, KF), histN(B, A, R, KR),
                              A != B.
mutHistT(A, B, MF + MR)    :- histT(A, B, MF), histT(B, A, MR),
                              A != B.

pairHistCost(E, A, B, @surprise(N, T, 50)) :-
    observable(E, R, "dyadic"), not mutualEvent(E), A != B,
    histN(A, B, R, N), histT(A, B, T).
pairHistCost(E, A, B, @surprise(N, T, 50)) :-
    observable(E, R, "dyadic"), mutualEvent(E),
    mutHistN(A, B, R, N), mutHistT(A, B, T).
pairHistCost(E, C, F, @surprise(N, T, 50)) :-
    observable(E, R, "front"), country(F),
    histN(C, C, R, N), histT(C, C, T).
pairHistCost(E, P, C, @surprise(N, T, 50)) :-
    observable(E, R, "pop_country"), popOf(P, C),
    histN(C, C, R, N), histT(C, C, T).
pairHistCost(E, C, P, @surprise(N, T, 50)) :-
    observable(E, R, "country_pop"), popOf(P, C),
    histN(C, C, R, N), histT(C, C, T).
pairHistCost(E, C, C, @surprise(N, T, 50)) :-
    observable(E, R, "solo"),
    histN(C, C, R, N), histT(C, C, T).

% where every dyad stands, per beat, canonical order — the envelope's
% own ungated reader (shapes.lp's levelAt is gated on hasShape; the
% gate must not depend on shapes being asked). ladder/1 is report.lp
% vocabulary; the files always load together
pairLevelAt(A, B, L, 0) :- hasPriors, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), 0).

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
% mid-story widens the envelope for later beats. costPair is in
% action-parameter order, canonicalized for the lookup; a dyadic
% event only has leveled rows and a domestic/front/solo event only an
% "any" row, so each beat finds exactly one judgment
pairLevelAt(A, B, L, t) :- hasPriors, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), t).
scoredLevel(t, L) :- costPair(t, A, B), A < B, pairLevelAt(A, B, L, t-1).
scoredLevel(t, L) :- costPair(t, A, B), B < A, pairLevelAt(B, A, L, t-1).

stepCost(t, W) :- eventName(t, N), actionBase(N, B), costPair(t, A, C),
                  scoredLevel(t, L), eventCost(B, A, C, L, W).
stepCost(t, W) :- eventName(t, N), actionBase(N, B), costPair(t, A, C),
                  eventCost(B, A, C, "any", W).

% under priors every event beat must find a judgment: a domain
% without ladder fluents, or a prior table missing a root, fails
% LOUDLY (admits no story) rather than telling ungated beats
priced(t) :- stepCost(t, _), acted(t).
:- hasPriors, acted(t), not priced(t).

% the envelope's one verdict: no event beat may be wildly against
% the observed record — everything inside the floor is equally
% admissible, and nothing is optimized
:- stepCost(t, W), surpriseMax(M), W > M, acted(t).

% ...and the pair-history gate's: no beat may tell a class the
% acting pair's own record refutes — the directional sibling of the
% floor above, keyed on the same scored pair. The floor is the
% standing pairFloor unless the class carries its own rootFloor
% (defaults.lp): a structurally rare class (force threats) needs a
% floor the pooled calibration would misread as refuted
histCost(t, B, W) :- eventName(t, N), actionBase(N, B), costPair(t, A, C),
                     pairHistCost(B, A, C, W).
histFloor(B, F) :- observable(B, R, _), rootFloor(R, F).
histFloor(B, F) :- observable(B, R, _), pairFloor(F), not rootFloor(R, _).
:- histCost(t, B, W), histFloor(B, F), W > F, acted(t).

% ...and the rare-class count gate (histMin, defaults.lp): a rare
% class's share is diluted alike on pairs that do and don't tell it,
% so on a well-reported pair the class must have a real COUNT
% history — 78 archived force threats are routine, 4 are coding
% noise, and the share floor cannot tell them apart. Thin pairs
% stay innocent, as everywhere in this file
:- eventName(t, N), actionBase(N, B), observable(B, R, _),
   histMin(R, K0, M0), costPair(t, A, C),
   histN(A, C, R, K), K < K0, histT(A, C, M), M >= M0, acted(t).

% each told beat's price in excess of the joint envelope's baseline
% (surpriseBase, defaults.lp) — the coin the envelope counts
beatSurplus(t, W - B) :- stepCost(t, W), surpriseBase(B), W > B,
                         acted(t).

% ...and the price itself, shown: which beats carry the story's
% surprise (pure diagnosis, nothing joins on it)
#show beatCost(t, W) : stepCost(t, W), acted(t).

#program check(t).

% the joint envelope's verdict: the story's total excess over the
% baseline may not top the slack (surpriseSlack, defaults.lp) —
% beats admissible one by one may still be jointly against the
% record
:- query(t), surpriseSlack(X), #sum { S, T : beatSurplus(T, S) } > X.
