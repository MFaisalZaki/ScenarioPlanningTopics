inevitableBy("divert", 2).

#program check(t).

deadlineMet(C,D) :- query(t), inevitableBy(C,D), eventName(C,TT), TT <= D.
:- query(t), inevitableBy(C,D), not deadlineMet(C,D).
