#defined numval/3.

#program base.

maxIntensity(M) :- M = #max{ L : actionIntensity(_,L) }, actionIntensity(_,M).

maxStanceRank(M) :- M = #max{ R : ladderRank(_,R) }, ladderRank(_,M).

tie(S,T,0) :- holds2(F,S,T,0), tieRel(F).
tie(S,T,0) :- holds2(F,T,S,0), tieRel(F).

stanceAt(S,T,R,0) :- holds2(F,S,T,0), ladderRank(F,R).

liveMark(F,S,T,0) :- holds2(F,S,T,0), pressureMark(F).

pressureStanding(S,T,0) :- liveMark(_,S,T,0).
pressureStanding(S,T,0) :- stanceAt(S,T,R,0), maxStanceRank(R).

capacity(A,X,0) :- capacityFluent(F), agent(A), numval(variable((F,A)), X, 0).
resourceOf(variable((F,A)), A) :- capacityFluent(F), agent(A).

affiliativeStake(S,T) :- motive(S, variable((F,S,T)), W), tieFluent(F), W > 0.
affiliativeStake(S,T) :- motive(S, variable((F,T,S)), W), tieFluent(F), W > 0.
adversarialStake(S,T) :- motive(S, variable((_,T,_)), W), W < 0, agent(T).
adversarialStake(S,T) :- motive(S, variable((_,_,T)), W), W < 0, agent(T).
adversarialStake(S,T) :- motive(S, variable((F,S,T)), W), W > 0, not tieFluent(F).
adversarialStake(S,T) :- motive(S, variable((_,T)),   W), W > 0, agent(T).

#program step(t).

tie(S,T,t) :- holds2(F,S,T,t), tieRel(F).
tie(S,T,t) :- holds2(F,T,S,t), tieRel(F).

stanceAt(S,T,R,t) :- holds2(F,S,T,t), ladderRank(F,R).

capacity(A,X,t) :- capacityFluent(F), agent(A), numval(variable((F,A)), X, t).

directed(N,S,T,t) :- event2(N,S,T,t),   agent(S), agent(T), not dyadExempt(N).
directed(N,S,T,t) :- event3(N,S,T,_,t), agent(S), agent(T), not dyadExempt(N),
                     not brokerSymClass(N).

interacted(S,T,t) :- involved(S,t), involved(T,t), S != T, agent(S), agent(T).
recentlyInteracted(S,T,t) :- interacted(S,T,TT), TT < t, TT >= t-contact_window.

coerciveBeat(S,T,t) :- directed(C,S,T,t), actionIntensity(C,L),
                       L >= serious_intensity.

warmBeat(S,T,t) :- directed(C,S,T,t), actionSign(C,neg).

downshift(S,T,t) :- stanceAt(S,T,R1,t-1), stanceAt(S,T,R2,t), R2 < R1.
upshift(S,T,t)   :- stanceAt(S,T,R1,t-1), stanceAt(S,T,R2,t), R2 > R1.

shiftN(S,T,t,up)   :- upshift(S,T,t),   S < T.
shiftN(S,T,t,up)   :- upshift(T,S,t),   S < T.
shiftN(S,T,t,down) :- downshift(S,T,t), S < T.
shiftN(S,T,t,down) :- downshift(T,S,t), S < T.

pairCalm(S,T,t) :- directed(N,S,T,t), settlingClass(N).
pairCalm(S,T,t) :- directed(N,T,S,t), settlingClass(N).

quarrelClosed(A,B,TT,t) :- coerciveBeat(A,B,TT), pairCalm(A,B,TS), TT < TS, TS < t.

brokered(M,S,T,t) :- event3(N,M,S,T,t), brokerSymClass(N).
brokered(M,S,T,t) :- event3(N,M,T,S,t), brokerSymClass(N).

steppedOver(F,S,T,t) :- pairCalm(S,T,t), holds2(F,S,T,t), pressureMark(F).
steppedOver(F,S,T,t) :- steppedOver(F,S,T,t-1), holds2(F,S,T,t).
liveMark(F,S,T,t)    :- holds2(F,S,T,t), pressureMark(F), not steppedOver(F,S,T,t).

pressureStanding(S,T,t) :- liveMark(_,S,T,t).
pressureStanding(S,T,t) :- stanceAt(S,T,R,t), maxStanceRank(R).
