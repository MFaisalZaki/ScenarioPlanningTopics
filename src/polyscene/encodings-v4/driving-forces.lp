#defined numval/3.

#program check(t).

trendMet(V,up)   :- query(t), trend(V,up),   numval(V,X0,0), numval(V,X1,t), X1 > X0.
trendMet(V,down) :- query(t), trend(V,down), numval(V,X0,0), numval(V,X1,t), X1 < X0.
:- query(t), trend(V,D), not trendMet(V,D).

classTold(C) :- query(t), inevitable(C), eventName(C,_).
:- query(t), inevitable(C), not classTold(C).

pairTold(C,S,T) :- query(t), inevitableOn(C,S,T), told(C,S,T,_).
:- query(t), inevitableOn(C,S,T), not pairTold(C,S,T).

:- query(t), endState(V,true),  not holds(V, value(V,true), t).
:- query(t), endState(V,false),     holds(V, value(V,true), t).

endStateFloorMet(V,K) :- query(t), endStateAtLeast(V,K), numval(V,X,t), X >= K.
endStateCeilMet(V,K)  :- query(t), endStateAtMost(V,K),  numval(V,X,t), X <= K.
:- query(t), endStateAtLeast(V,K), not endStateFloorMet(V,K).
:- query(t), endStateAtMost(V,K),  not endStateCeilMet(V,K).
