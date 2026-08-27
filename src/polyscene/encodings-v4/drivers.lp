#program base.

#show drivenBy/2.

believedLiveMark(A,F,X,Y,0) :- believedHolds2(A,F,X,Y,0), pressureMark(F).
believedTopRung(A,X,Y,0)    :- believedHolds2(A,L,X,Y,0), ladderRank(L,R),
                               maxStanceRank(R).
believedPressure(A,X,Y,0)   :- believedLiveMark(A,_,X,Y,0).
believedPressure(A,X,Y,0)   :- believedTopRung(A,X,Y,0).
believedFoe(A,S,U,0) :- believedHolds2(A,L,S,U,0), ladderRank(L,R),
                        R >= hostile_rank, agent(S), enable(drivers).
believedFoe(A,S,U,0) :- believedHolds2(A,L,U,S,0), ladderRank(L,R),
                        R >= hostile_rank, agent(S), enable(drivers).
believedFoe(A,S,U,0) :- believedPressure(A,U,S,0), agent(S), enable(drivers).

#program step(t).

driven(S,T,t)   :- driver(S,T,_,_,t).
drivenBy(t,R)   :- driver(_,_,R,_,t).
chainEdge(TT,t) :- driver(_,_,_,TT,t), TT != none, TT < t.

driver(S,T,told_pressure(T,S),TT,t) :-
    enable(drivers), warmBeat(S,T,t), coerciveBeat(T,S,TT), TT < t,
    not quarrelClosed(T,S,TT,t).
driver(S,T,own_campaign(S,T),TT,t) :-
    enable(drivers), warmBeat(S,T,t), coerciveBeat(S,T,TT), TT < t,
    not quarrelClosed(S,T,TT,t).

believedLiveMark(A,F,X,Y,t) :- believedHolds2(A,F,X,Y,t), pressureMark(F),
                               not steppedOver(F,X,Y,t).
believedTopRung(A,X,Y,t)    :- believedHolds2(A,L,X,Y,t), ladderRank(L,R),
                               maxStanceRank(R).
believedPressure(A,X,Y,t)   :- believedLiveMark(A,_,X,Y,t).
believedPressure(A,X,Y,t)   :- believedTopRung(A,X,Y,t).
believedFoe(A,S,U,t) :- believedHolds2(A,L,S,U,t), ladderRank(L,R),
                        R >= hostile_rank, agent(S), enable(drivers).
believedFoe(A,S,U,t) :- believedHolds2(A,L,U,S,t), ladderRank(L,R),
                        R >= hostile_rank, agent(S), enable(drivers).
believedFoe(A,S,U,t) :- believedPressure(A,U,S,t), agent(S), enable(drivers).

driver(S,T,under_pressure(T,S),none,t) :-
    enable(drivers), warmBeat(S,T,t), believedPressure(S,T,S,t-1),
    pressureStanding(T,S,t-1).
driver(S,T,believed(under_pressure(T,S)),none,t) :-
    enable(drivers), warmBeat(S,T,t), believedPressure(S,T,S,t-1),
    not pressureStanding(T,S,t-1).

driver(S,T,bond(S,T),none,t) :-
    enable(drivers), warmBeat(S,T,t), affiliativeStake(S,T).
driver(S,T,bond(T,S),none,t) :-
    enable(drivers), warmBeat(S,T,t), affiliativeStake(T,S).

driver(S,T,reciprocity(T),TT,t) :-
    enable(drivers), warmBeat(S,T,t), warmBeat(T,S,TT), TT < t,
    motiveDriven(TT).

driver(S,T,mutual_hurt(S,T),none,t) :-
    enable(drivers), warmBeat(S,T,t),
    capacity(S,X,t-1), X <= hurt_floor, capacity(T,Y,t-1), Y <= hurt_floor.
driver(S,T,told_losses(S),none,t) :-
    enable(drivers), warmBeat(S,T,t),
    capacity(S,X0,0), capacity(S,X1,t-1), X1 < X0.
driver(S,T,strain(S),none,t) :-
    enable(drivers), warmBeat(S,T,t), capacity(S,X,t-1), X <= strain_floor.

foeOf(S,U,t) :- enable(drivers), agent(S), stanceAt(S,U,R,t-1), R >= hostile_rank.
foeOf(S,U,t) :- enable(drivers), agent(S), stanceAt(U,S,R,t-1), R >= hostile_rank.
foeOf(S,U,t) :- enable(drivers), agent(S), pressureStanding(U,S,t-1).
driver(S,T,common_foe(U),none,t) :-
    enable(drivers), warmBeat(S,T,t),
    believedFoe(S,S,U,t-1), believedFoe(S,T,U,t-1),
    foeOf(S,U,t), foeOf(T,U,t), U != S, U != T.
driver(S,T,believed(common_foe(U)),none,t) :-
    enable(drivers), warmBeat(S,T,t),
    believedFoe(S,S,U,t-1), believedFoe(S,T,U,t-1),
    not sharedFoeTruly(S,T,U,t), U != S, U != T.
sharedFoeTruly(S,T,U,t) :- warmBeat(S,T,t), foeOf(S,U,t), foeOf(T,U,t).

trulyEncircled(S,t) :- enable(drivers), warmBeat(S,_,t),
                       3 <= #count{ U : foeOf(S,U,t) }.
driver(S,T,encircled(S),none,t) :-
    enable(drivers), warmBeat(S,T,t), trulyEncircled(S,t),
    3 <= #count{ U : believedFoe(S,S,U,t-1) }.
driver(S,T,believed(encircled(S)),none,t) :-
    enable(drivers), warmBeat(S,T,t), not trulyEncircled(S,t),
    3 <= #count{ U : believedFoe(S,S,U,t-1) }.

topStance(S,U,t) :- enable(drivers), stanceAt(S,U,R,t-1), maxStanceRank(R).
topStance(S,U,t) :- enable(drivers), stanceAt(U,S,R,t-1), maxStanceRank(R).
believedSecondFront(S,U,t) :- enable(drivers), believedTopRung(S,S,U,t-1).
believedSecondFront(S,U,t) :- enable(drivers), believedTopRung(S,U,S,t-1).
driver(S,T,second_front(S,U),none,t) :-
    enable(drivers), warmBeat(S,T,t), believedSecondFront(S,U,t),
    topStance(S,U,t), U != T, U != S.
driver(S,T,believed(second_front(S,U)),none,t) :-
    enable(drivers), warmBeat(S,T,t), believedSecondFront(S,U,t),
    not topStance(S,U,t), U != T, U != S.

driver(S,T,thread(S,T),TT,t) :-
    enable(drivers), warmBeat(S,T,t), interacted(S,T,TT), TT < t,
    motiveDriven(TT).

channelSuperseded(S,T,TT,t) :- enable(drivers), brokered(_,S,T,TT),
    brokered(_,S,T,TT2), TT < TT2, TT2 < t.
driver(S,T,brokered_channel(M),TT,t) :-
    enable(drivers), warmBeat(S,T,t), brokered(M,S,T,TT), TT < t,
    not channelSuperseded(S,T,TT,t).
