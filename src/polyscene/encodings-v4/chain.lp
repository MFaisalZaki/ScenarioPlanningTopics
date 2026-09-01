#defined orGroup/2.
#defined orDisjunct/5.
#defined orDisjunctFails/4.
#defined bounded/1.

#defined numPrecondition/4.
#defined numEffect/3.
#defined numAssign/3.
#defined numVariable/1.

#program base.

readsNumeric(A,V) :- numPrecondition(A,_,expr(V,_),_), V != none.
readsNumeric(A,V) :- numPrecondition(A,_,_,expr(V,_)), V != none.

#program step(t).

written(V,t)     :- modified(V,t), not numVariable(V).
standingWrite(V,Val,t,t)  :- caused(V,Val,t), not numVariable(V).
standingWrite(V,Val,T1,t) :- standingWrite(V,Val,T1,t-1), not written(V,t).
supports(T1,t) :- occurs(A,t), precondition(A,V,Val), standingWrite(V,Val,T1,t-1).

supports(T1,t) :- chain_or = 1, occurs(A,t), orGroup(A,G),
                  orDisjunct(A,G,D,V,Val), not orDisjunctFails(A,G,D,t),
                  standingWrite(V,Val,T1,t-1).

wroteNumeric(V,t)  :- occurs(A,t), numEffect(A,V,D), D != 0, not bounded(V).
wroteNumeric(V,t)  :- caused(V,Val,t), numVariable(V), bounded(V),
                      not holds(V,Val,t-1).
wroteNumeric(V,t)  :- occurs(A,t), numAssign(A,V,_).

selfInflictedNumeric(V,T1,t) :- actor(C,t), actor(C,T1), resourceOf(V,C).
supports(T1,t) :- occurs(A,t), readsNumeric(A,V), wroteNumeric(V,T1), T1 < t,
                  not selfInflictedNumeric(V,T1,t).
grounded(t)    :- supports(_,t).

chainEdge(TT,t) :- supports(TT,t).
