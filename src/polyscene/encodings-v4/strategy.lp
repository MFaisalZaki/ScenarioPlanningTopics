#program base.

:- redLine(P,_,_,_),    not policyResponds(P).
:- response(P,_,_,_,_), not policyTriggers(P).
policyResponds(P) :- response(P,_,_,_,_).
policyTriggers(P) :- redLine(P,_,_,_).

#program check(t).

:- query(t), commit(A,TT),        not occurs(A,TT).
:- query(t), commitOn(C,S,T,TT),  not told(C,S,T,TT).
:- query(t), refrain(C),          eventName(C,_).
:- query(t), refrainOn(C,S,T),    told(C,S,T,_).
:- query(t), sitsOut(A),          actor(A,_).

crossed(P,TT) :- query(t), redLine(P,C,S,T), told(C,S,T,TT).

respondedTo(P,TT) :- crossed(P,TT), response(P,C,X,Y,K),
                     told(C,X,Y,TR), TT < TR, TR <= TT+K.

:- query(t), crossed(P,TT), response(P,_,_,_,K), TT + K <= t,
   not respondedTo(P,TT).

#show crossed/2.
