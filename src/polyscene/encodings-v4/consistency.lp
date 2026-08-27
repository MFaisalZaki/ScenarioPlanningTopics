#defined numval/3.
#defined numVariable/1.
#defined grounded/1.

#program base.

:- incompatible(V1,_,_,_), not variable(V1).
:- incompatible(_,_,V2,_), not variable(V2).
:- incompatible(_,B,_,_),  B != true, B != false.
:- incompatible(_,_,_,B),  B != true, B != false.
:- incompatibleAtLeast(V1,_,_,_), not numVariable(V1).
:- incompatibleAtLeast(_,_,V2,_), not numVariable(V2).

watched(V) :- incompatible(V,_,_,_).
watched(V) :- incompatible(_,_,V,_).

at(V,true,0)  :- watched(V), holds(V, value(V,true), 0).
at(V,false,0) :- watched(V), not holds(V, value(V,true), 0).

:- incompatible(V1,B1,V2,B2), at(V1,B1,0), at(V2,B2,0).
:- incompatibleAtLeast(V1,K1,V2,K2), numval(V1,X1,0), numval(V2,X2,0),
   X1 >= K1, X2 >= K2.

#program step(t).

at(V,true,t)  :- watched(V), holds(V, value(V,true), t).
at(V,false,t) :- watched(V), not holds(V, value(V,true), t).

:- incompatible(V1,B1,V2,B2), at(V1,B1,t), at(V2,B2,t).
:- incompatibleAtLeast(V1,K1,V2,K2), numval(V1,X1,t), numval(V2,X2,t),
   X1 >= K1, X2 >= K2.

#program check(t).

firstBeat(TF) :- query(t), TF = #min{ TT : acted(TT) }.

:- connected = 1, query(t), acted(TT), not grounded(TT),
   firstBeat(TF), TT > TF.

implausibility(continuity, episodic(TT), TT, w_loose_thread) :-
    connected != 1, query(t), acted(TT), not grounded(TT),
    firstBeat(TF), TT > TF.
