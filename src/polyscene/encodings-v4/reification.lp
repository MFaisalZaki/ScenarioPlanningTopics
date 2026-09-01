#program base.

holds1(N,A,0)   :- holds(variable((N,A)),   value(variable((N,A)),true),   0).
holds2(N,A,B,0) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), 0).

#program step(t).

event1(@base(N),A,t)       :- occurs(action((N,A)), t).
event2(@base(N),A,B,t)     :- occurs(action((N,A,B)), t).
event3(@base(N),A,B,C,t)   :- occurs(action((N,A,B,C)), t).
event4(@base(N),A,B,C,D,t) :- occurs(action((N,A,B,C,D)), t).

eventName(N,t) :- event1(N,_,t).
eventName(N,t) :- event2(N,_,_,t).
eventName(N,t) :- event3(N,_,_,_,t).
eventName(N,t) :- event4(N,_,_,_,_,t).

told(N,A,B,t) :- event2(N,A,B,t).
told(N,A,B,t) :- event3(N,A,B,_,t).
told(N,A,B,t) :- event4(N,A,B,_,_,t).

involved(A,t) :- event1(_,A,t).
involved(A,t) :- event2(_,A,_,t).     involved(B,t) :- event2(_,_,B,t).
involved(A,t) :- event3(_,A,_,_,t).   involved(B,t) :- event3(_,_,B,_,t).
involved(C,t) :- event3(_,_,_,C,t).
involved(A,t) :- event4(_,A,_,_,_,t). involved(B,t) :- event4(_,_,B,_,_,t).
involved(C,t) :- event4(_,_,_,C,_,t). involved(D,t) :- event4(_,_,_,_,D,t).

actor(A,t) :- event1(_,A,t).       actor(A,t) :- event2(_,A,_,t).
actor(A,t) :- event3(_,A,_,_,t).   actor(A,t) :- event4(_,A,_,_,_,t).

holds1(N,A,t)   :- holds(variable((N,A)),   value(variable((N,A)),true),   t).
holds2(N,A,B,t) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), t).

:- occurs(_,t), not eventName(_,t).
