%% plausibility.lp -- the generic implausibility families (v4).
%%
%% THE PLAUSIBILITY GATE'S CHARGE SIDE. The planner guarantees only
%% causal POSSIBILITY (every beat executes); the scenario planning
%% literature's plausibility bar -- would an informed audience accept
%% this could happen? -- is higher, and this file is its model: every
%% dramaturgical "that would not happen" charge, by family:
%%
%%   contact      bolt            a serious move between strangers
%%   pacing       ladder_jump     a top-rung move with no prelude
%%                bad_faith       stance down-and-back-up in a window
%%                see_saw         a pair's stance reversing twice
%%                drift_glut      net drift beyond the record's churn
%%   repetition   stutter/retold  reruns read staged
%%   motivation   thaw_from_nowhere   conciliation with no driver
%%   selfinterest kick_when_down  a grave move on a ruined target
%%                own_goal        moving the world against your stake
%%   novelty      base_rate/unlisted   how rare is this class?
%%
%% Each charge is a reified implausibility/4 tuple on the shared bus
%% that budget.lp reads: realism is a GATE, not a score -- the charges
%% price a telling, the pool caps admit or refuse it, and no
%% probability is attached to anything. Per-beat charges live in
%% step(t) and are NOT query-gated; whole-story charges (drift_glut,
%% see_saw) live in check(t) and ARE query-gated. Reads the interface,
%% world and reification; depends on tuning.lp for every weight and
%% threshold.

%% ========================================================================
#program base.

% the rarity table's coverage (novelty family)
rarityListed(N) :- rarity(N,_).

%% ========================================================================
#program step(t).

% --- contact: no bolts from the blue --------------------------------------
implausibility(contact, bolt(C,S,T), t, w_bolt) :-
    directed(C,S,T,t), actionSign(C,pos), actionIntensity(C,L), L >= 1,
    not tie(S,T,t-1), not recentlyInteracted(S,T,t).

% --- pacing: escalation moves like a ladder --------------------------------
% a top-rung move with no prelude: no earlier serious beat on the
% pair and no standing pressure
prelude(S,T,t) :- coerciveBeat(S,T,TT), TT < t.
prelude(S,T,t) :- pressureStanding(S,T,t-1).
implausibility(pacing, ladder_jump(C,S,T), t, w_ladder_jump) :-
    directed(C,S,T,t), actionIntensity(C,M), maxIntensity(M),
    not prelude(S,T,t).

% the class-blind wiggle: the stance stepped down and back up on the
% same pair within the window, via quiet moves (loud re-escalations
% are the domain's flip-flop machinery's business)
loudBeat(S,T,t) :- coerciveBeat(S,T,t).
loudBeat(S,T,t) :- coerciveBeat(T,S,t).
implausibility(pacing, bad_faith(S,T), t, w_bad_faith) :-
    shiftN(S,T,t,up), shiftN(S,T,TT,down), TT >= t-bad_faith_window, TT < t,
    not loudBeat(S,T,t).

% --- repetition: dramaturgy -----------------------------------------------
% the same action twice in a row
repeatedAction(t) :- occurs(A,t), occurs(A,t-1).
implausibility(repetition, stutter(N), t, w_stutter) :-
    repeatedAction(t), eventName(N,t), not sustainedClass(N).

% retelling: the same event class on the same principals anywhere in
% the telling reads staged. told/4 is the principals' normal form
% (reification.lp), so one rule covers arities 2..4...
implausibility(repetition, retold(N,A), t, w_retold) :-
    event1(N,A,t), event1(N,A,TT), TT < t, not sustainedClass(N).
implausibility(repetition, retold(N,A,B), t, w_retold) :-
    told(N,A,B,t), told(N,A,B,TT), TT < t, not sustainedClass(N).

% ...and direction-blind for the classes whose telling is symmetric:
% the argument-swapped rerun is the same beat
implausibility(repetition, retold(N,A,B), t, w_retold) :-
    told(N,A,B,t), told(N,B,A,TT), TT < t, symmetricClass(N).
% the brokered pair swaps the same way under the same broker
implausibility(repetition, retold(N,M,S,T), t, w_retold) :-
    event3(N,M,S,T,t), event3(N,M,T,S,TT), TT < t, brokerSymClass(N).

% --- motivation: conciliation needs a reason -------------------------------
% the gate: a sign-neg act the domain prices (gateWeight) pays unless
% a driver was found (driven/3 -- topic-supplied until the driver
% layers return). WHY a beat is driven is the drivenBy ledger.
implausibility(motivation, thaw_from_nowhere(C,S,T), t, W) :-
    directed(C,S,T,t), actionSign(C,neg), gateWeight(C,W),
    not driven(S,T,t).

% a beat this family did not price is motive-driven: motivation
% propagates along the chain, and it looks strictly backwards, so the
% recursion through negation is stratified by time
motiveDriven(t) :- acted(t), not motivePriced(t).
motivePriced(t) :- implausibility(motivation,_,t,_).

% --- selfinterest: actors act in their own interest ------------------------
implausibility(selfinterest, kick_when_down(C,S,T), t, w_kick) :-
    directed(C,S,T,t), actionIntensity(C,L), L >= grave_intensity,
    capacity(T,X,t-1), X <= capacity_floor.

% an own goal: one action per beat means the beat's actor owns every
% state change of the beat -- charge whoever moves the world against
% their own stake, proportional to the stake and never free: the
% ceiling division prices the smallest stake at 1, where a floor
% would emit weight-0 charges (ledger noise, and a stake sold off
% for nothing)
% (an exogenous flip is the world's doing, not the beat's actor's --
% worldMoved exempts it, or the actor on stage would answer for drift)
stakeLost(C,V,t) :- motive(C,V,W), W > 0,
    holds(V, value(V,true), t-1), not holds(V, value(V,true), t),
    not worldMoved(V,t).
stakeLost(C,V,t) :- motive(C,V,W), W < 0,
    not holds(V, value(V,true), t-1), holds(V, value(V,true), t),
    not worldMoved(V,t).
implausibility(selfinterest, own_goal(C,V), t, WW) :-
    stakeLost(C,V,t), actor(C,t), motive(C,V,W),
    WW = (|W|+stake_unit-1)/stake_unit.

% --- novelty: how rare is this kind of event? ------------------------------
% Two prices, and the SPECIFIC one wins. A topic that can say how rare a
% class is ON THIS PAIR supplies rarityOn/4, and a beat whose first two
% arguments are its acting pair is charged at that pair's own base rate
% instead of the class-wide one. The pair is read off the beat through
% told/4, reification's principals' normal form. A class whose leading
% arguments are NOT an acting pair simply gets no rarityOn/4 fact and
% falls back; so does every topic that never defines rarityOn/4 at all.
dyadPriced(N,t) :- eventName(N,t), told(N,A,B,t), rarityOn(N,A,B,_).

implausibility(novelty, base_rate(N), t, W) :-
    eventName(N,t), told(N,A,B,t), rarityOn(N,A,B,W).
implausibility(novelty, base_rate(N), t, W) :-
    eventName(N,t), rarity(N,W), not dyadPriced(N,t).
implausibility(novelty, unlisted(N),  t, w_unlisted) :-
    eventName(N,t), not rarityListed(N), not dyadPriced(N,t).

%% ========================================================================
#program check(t).

% --- pacing, judged whole -------------------------------------------------
% net drift: a story may drift, net, only about as far as the record's
% own churn admits. The TALLY is the normalized shifts (shiftN: one
% count per world-shift, whichever direction the domain stores the
% stance fluent in); the ALLOWANCE is calibrated in ORDERED-pair
% instances -- pairCount ranges over ordered pairs, and driftRate's
% pair-periods are counted the same way -- so the tally is doubled
% (2*N) to meet it in the same unit.
pairCount(P) :- query(t), P = #count{ S,T : agent(S), agent(T), S != T }.
downshiftCount(D) :- query(t), D = #count{ S,T,TT : shiftN(S,T,TT,down) }.
upshiftCount(U)   :- query(t), U = #count{ S,T,TT : shiftN(S,T,TT,up) }.
implausibility(pacing, drift_glut, t, (2*N-A)*2) :-
    query(t), downshiftCount(D), upshiftCount(U), N = |D-U|,
    driftRate(K,M), M > 0, pairCount(P), A = (P*t*K)/M + 2, 2*N > A.

% the see-saw, spacing-immune: one direction reversal is a story arc;
% every further reversal on the same pair pays wherever it lands
shiftBetween(S,T,T1,T2) :- shiftN(S,T,T1,_), shiftN(S,T,T2,_),
                           shiftN(S,T,TM,_), T1 < TM, TM < T2.
reversal(S,T,T2) :- shiftN(S,T,T1,D1), shiftN(S,T,T2,D2), D1 != D2,
                    T1 < T2, not shiftBetween(S,T,T1,T2).
implausibility(pacing, see_saw(S,T), TT, w_see_saw) :-
    query(t), reversal(S,T,TT), reversal(S,T,TT1), TT1 < TT.
