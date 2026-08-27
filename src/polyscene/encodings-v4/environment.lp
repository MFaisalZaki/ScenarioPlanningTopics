#defined drift/3.
#defined driftWhile/4.
#defined scheduledEvent/2.
#defined eventSets/3.
#defined eventAdds/3.
#defined postcondition/4.
#defined numEffect/3.
#defined numAssign/3.
#defined numVariable/1.
#defined bounded/1.

#program base.

:- drift(V,_,_),        not numVariable(V).
:- driftWhile(V,_,_,_), not numVariable(V).
:- driftWhile(_,_,_,W), not variable(W).
:- eventSets(_,V,_),    not variable(V).
:- eventSets(_,_,B),    B != true, B != false.
:- eventAdds(_,V,_), not numVariable(V).
:- drift(_,_,P),        P < 1.
:- driftWhile(_,_,P,_), P < 1.

#program step(t).

beatWrote(V,t) :- occurs(A,t), postcondition(A,_,V,_).
beatWrote(V,t) :- occurs(A,t), numEffect(A,V,_).
beatWrote(V,t) :- occurs(A,t), numAssign(A,V,_).

happened(E,t) :- scheduledEvent(E,t).

worldCaused(V, value(V,true), t)  :- happened(E,t), eventSets(E,V,true),
                                   not beatWrote(V,t),
                                   not holds(V, value(V,true), t-1).
worldCaused(V, value(V,false), t) :- happened(E,t), eventSets(E,V,false),
                                   not beatWrote(V,t),
                                   holds(V, value(V,true), t-1).

:- worldCaused(V,Val1,t), worldCaused(V,Val2,t), Val1 != Val2.
caused(V,Val,t) :- worldCaused(V,Val,t).

driftDue(V,uncond,D,t) :- drift(V,D,P), (t \ P) = 0.
driftDue(V,W,D,t)      :- driftWhile(V,D,P,W), (t \ P) = 0,
                          holds(W, value(W,true), t-1).

worldShiftDue(V,t) :- driftDue(V,_,_,t),                 not beatWrote(V,t).
worldShiftDue(V,t) :- happened(E,t), eventAdds(E,V,_), not beatWrote(V,t).
worldDelta(V,TD,t) :- worldShiftDue(V,t),
    TD = #sum{ D,R : driftDue(V,R,D,t) ;
               D,ev(E) : happened(E,t), eventAdds(E,V,D) }.

caused(V, value(V, X + TD), t) :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  not bounded(V).
caused(V, value(V, X + TD), t) :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  numBound(V, LB, UB),
                                  X + TD >= LB, X + TD <= UB.
caused(V, value(V, LB), t)     :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  numBound(V, LB, _), X + TD < LB.
caused(V, value(V, UB), t)     :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  numBound(V, _, UB), X + TD > UB.

worldMoved(V,t) :- worldCaused(V,_,t).
worldMoved(V,t) :- worldDelta(V,TD,t), TD != 0.

wroteNumeric(V,t) :- worldDelta(V,TD,t), TD != 0, not bounded(V).

#show happened/2.
