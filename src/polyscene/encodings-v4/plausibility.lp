#program base.

rarityListed(N) :- rarity(N,_).

#program step(t).

implausibility(contact, bolt(C,S,T), t, w_bolt) :-
    directed(C,S,T,t), actionSign(C,pos), actionIntensity(C,L), L >= 1,
    not tie(S,T,t-1), not recentlyInteracted(S,T,t).

prelude(S,T,t) :- coerciveBeat(S,T,TT), TT < t.
prelude(S,T,t) :- pressureStanding(S,T,t-1).
implausibility(pacing, ladder_jump(C,S,T), t, w_ladder_jump) :-
    directed(C,S,T,t), actionIntensity(C,M), maxIntensity(M),
    not prelude(S,T,t).

loudBeat(S,T,t) :- coerciveBeat(S,T,t).
loudBeat(S,T,t) :- coerciveBeat(T,S,t).
implausibility(pacing, bad_faith(S,T), t, w_bad_faith) :-
    shiftN(S,T,t,up), shiftN(S,T,TT,down), TT >= t-bad_faith_window, TT < t,
    not loudBeat(S,T,t).

repeatedAction(t) :- occurs(A,t), occurs(A,t-1).
implausibility(repetition, stutter(N), t, w_stutter) :-
    repeatedAction(t), eventName(N,t), not sustainedClass(N).

implausibility(repetition, retold(N,A), t, w_retold) :-
    event1(N,A,t), event1(N,A,TT), TT < t, not sustainedClass(N).
implausibility(repetition, retold(N,A,B), t, w_retold) :-
    told(N,A,B,t), told(N,A,B,TT), TT < t, not sustainedClass(N).

implausibility(repetition, retold(N,A,B), t, w_retold) :-
    told(N,A,B,t), told(N,B,A,TT), TT < t, symmetricClass(N).

implausibility(repetition, retold(N,M,S,T), t, w_retold) :-
    event3(N,M,S,T,t), event3(N,M,T,S,TT), TT < t, brokerSymClass(N).

implausibility(motivation, thaw_from_nowhere(C,S,T), t, W) :-
    directed(C,S,T,t), actionSign(C,neg), gateWeight(C,W),
    not driven(S,T,t).

motiveDriven(t) :- acted(t), not motivePriced(t).
motivePriced(t) :- implausibility(motivation,_,t,_).

implausibility(selfinterest, kick_when_down(C,S,T), t, w_kick) :-
    directed(C,S,T,t), actionIntensity(C,L), L >= grave_intensity,
    capacity(T,X,t-1), X <= capacity_floor.

stakeLost(C,V,t) :- motive(C,V,W), W > 0,
    holds(V, value(V,true), t-1), not holds(V, value(V,true), t),
    not worldMoved(V,t).
stakeLost(C,V,t) :- motive(C,V,W), W < 0,
    not holds(V, value(V,true), t-1), holds(V, value(V,true), t),
    not worldMoved(V,t).
implausibility(selfinterest, own_goal(C,V), t, WW) :-
    stakeLost(C,V,t), actor(C,t), motive(C,V,W),
    WW = (|W|+stake_unit-1)/stake_unit.

dyadPriced(N,t) :- eventName(N,t), told(N,A,B,t), rarityOn(N,A,B,_).

implausibility(novelty, base_rate(N), t, W) :-
    eventName(N,t), told(N,A,B,t), rarityOn(N,A,B,W).
implausibility(novelty, base_rate(N), t, W) :-
    eventName(N,t), rarity(N,W), not dyadPriced(N,t).
implausibility(novelty, unlisted(N),  t, w_unlisted) :-
    eventName(N,t), not rarityListed(N), not dyadPriced(N,t).

#program check(t).

pairCount(P) :- query(t), P = #count{ S,T : agent(S), agent(T), S != T }.
downshiftCount(D) :- query(t), D = #count{ S,T,TT : shiftN(S,T,TT,down) }.
upshiftCount(U)   :- query(t), U = #count{ S,T,TT : shiftN(S,T,TT,up) }.
implausibility(pacing, drift_glut, t, (2*N-A)*2) :-
    query(t), downshiftCount(D), upshiftCount(U), N = |D-U|,
    driftRate(K,M), M > 0, pairCount(P), A = (P*t*K)/M + 2, 2*N > A.

shiftBetween(S,T,T1,T2) :- shiftN(S,T,T1,_), shiftN(S,T,T2,_),
                           shiftN(S,T,TM,_), T1 < TM, TM < T2.
reversal(S,T,T2) :- shiftN(S,T,T1,D1), shiftN(S,T,T2,D2), D1 != D2,
                    T1 < T2, not shiftBetween(S,T,T1,T2).
implausibility(pacing, see_saw(S,T), TT, w_see_saw) :-
    query(t), reversal(S,T,TT), reversal(S,T,TT1), TT1 < TT.
