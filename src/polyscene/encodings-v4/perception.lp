#defined believes/3.
#defined covertClass/1.
#defined postcondition/4.
#defined precondition/3.
#defined numVariable/1.
#defined worldMoved/2.

#program base.

:- believes(A,_,_), not agent(A).
:- believes(_,V,_), not variable(V).
:- believes(_,V,_), numVariable(V).
:- believes(_,_,B), B != true, B != false.

beliefWatched(V) :- believes(_,V,_).
covertAction(action((N,A1)))           :- action(action((N,A1))),
                                          C = @base(N), covertClass(C).
covertAction(action((N,A1,A2)))        :- action(action((N,A1,A2))),
                                          C = @base(N), covertClass(C).
covertAction(action((N,A1,A2,A3)))     :- action(action((N,A1,A2,A3))),
                                          C = @base(N), covertClass(C).
covertAction(action((N,A1,A2,A3,A4)))  :- action(action((N,A1,A2,A3,A4))),
                                          C = @base(N), covertClass(C).
beliefWatched(V) :- covertAction(A), postcondition(A,_,V,_),
                    not numVariable(V).

selfFacing(A, variable((F,A)))   :- beliefWatched(variable((F,A))),   agent(A).
selfFacing(A, variable((F,A,B))) :- beliefWatched(variable((F,A,B))), agent(A).

misperception(A,V,true,0)  :- believes(A,V,true),  agent(A),
                              not holds(V, value(V,true), 0).
misperception(A,V,false,0) :- believes(A,V,false), agent(A),
                              holds(V, value(V,true), 0).

believedHolds2(A,F,X,Y,0) :- holds2(F,X,Y,0), agent(A),
                             not misperception(A, variable((F,X,Y)), false, 0).
believedHolds2(A,F,X,Y,0) :- misperception(A, variable((F,X,Y)), true, 0).

#program step(t).

sees(A,t) :- actor(A,t).

believedHolds2(A,F,X,Y,t) :- holds2(F,X,Y,t), agent(A),
                             not misperception(A, variable((F,X,Y)), false, t).
believedHolds2(A,F,X,Y,t) :- misperception(A, variable((F,X,Y)), true, t).

flipped(V,t)    :- beliefWatched(V), caused(V,Val,t), not holds(V,Val,t-1).
covertNow(t)    :- eventName(N,t), covertClass(N).
covertFlip(V,t) :- flipped(V,t), covertNow(t), not worldMoved(V,t).
publicFlip(V,t) :- flipped(V,t), not covertFlip(V,t).

priorBelief(A,V,B,t)     :- misperception(A,V,B,t-1).
priorBelief(A,V,true,t)  :- beliefWatched(V), agent(A),
                            holds(V, value(V,true), t-1),
                            not misperception(A,V,_,t-1).
priorBelief(A,V,false,t) :- beliefWatched(V), agent(A),
                            not holds(V, value(V,true), t-1),
                            not misperception(A,V,_,t-1).

wrongAt(V,true,t)  :- beliefWatched(V), not holds(V, value(V,true), t).
wrongAt(V,false,t) :- beliefWatched(V), holds(V, value(V,true), t).

misperception(A,V,B,t) :- covertFlip(V,t), agent(A), not sees(A,t),
                          priorBelief(A,V,B,t), wrongAt(V,B,t),
                          not selfFacing(A,V).

misperception(A,V,B,t) :- misperception(A,V,B,t-1), wrongAt(V,B,t),
                          not corrected(A,V,t).

corrected(A,V,t) :- publicFlip(V,t), agent(A).
corrected(A,V,t) :- covertFlip(V,t), sees(A,t).
corrected(A,V,t) :- actor(A,t), occurs(Act,t), precondition(Act,V,_).

surprised(A,t) :- misperception(A,V,_,t-1), corrected(A,V,t).

implausibility(knowledge, unknowable(N,S), t, w_unknowable) :-
    occurs(Act,t), actor(S,t), eventName(N,t),
    precondition(Act,V,_), misperception(S,V,_,t-1).

#show surprised/2.
#show misperception/4.
