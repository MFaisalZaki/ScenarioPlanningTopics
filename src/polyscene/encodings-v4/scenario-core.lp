#defined numEffect/3.
#defined numAssign/3.
#defined numVariable/1.
#defined worldMoved/2.

#program base.

holds(V, value(V,false), 0) :-
    variable(V), not initialState(V, value(V,true)), not numVariable(V).

#show occurs/2.

bounded(V) :- numBound(V, _, _).

:- numBound(V, LB, UB), LB > UB.
:- numBound(V, LB, UB), numBound(V, LB2, UB2), (LB, UB) != (LB2, UB2).

#program step(t).

{occurs(Action, t) : action(Action)} 1.
acted(t)   :- occurs(_, t).
stopped(t) :- not acted(t).

beatMoved(t) :- caused(V,Val,t), not holds(V,Val,t-1), not worldMoved(V,t).
beatMoved(t) :- occurs(A,t), numEffect(A,V,D), D != 0, not bounded(V).
beatMoved(t) :- occurs(A,t), numAssign(A,V,K), not holds(V,value(V,K),t-1).
:- acted(t), not beatMoved(t).

:- acted(t), stopped(t-1), t > 1.

caused(V, value(V, X + D), t) :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 not bounded(V).

caused(V, value(V, X + D), t) :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 numBound(V, LB, UB),
                                 X + D >= LB, X + D <= UB.
caused(V, value(V, LB), t)    :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 numBound(V, LB, _), X + D < LB.
caused(V, value(V, UB), t)    :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 numBound(V, _, UB), X + D > UB.

#program check(t).

:- query(t), t >= min_len, not acted(min_len).
:- query(t), t <  min_len, not acted(t).

:- query(t), occurs(_,TT), TT > t.
