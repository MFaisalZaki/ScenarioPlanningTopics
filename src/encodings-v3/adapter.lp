%% adapter.lp -- bridge between the compiled trajectory program and the
%% portfolio layer (see README.md). The task program is ASPPlanner's
%% sequential-horizon encoding plus the compiled cameo task facts, which
%% supply: variable/1, numVariable/1, initialState/2, has/2 (base);
%% occurs/2, holds/3, numval/3 (step); #external query(t) (check).
%% acted/1 and stopped/1 come from choice.lp. @canon is supplied by the
%% driver's grounding context (main_v3.py) -- no #script blocks here.

#program base.
#defined predet/2.  #defined pole/4.  #defined desc/2.

% closed-world completion: boolean variables unlisted initially are false.
% (Compiled inits list only true atoms; preconditions need explicit false.
% Same rule the v1 pipeline carries in soundness.lp.)
holds(V, value(V,false), 0) :-
    variable(V), not initialState(V, value(V,true)), not numVariable(V).

country(C) :- has(C, type("country")).

h1(N,A,0)   :- holds(variable((N,A)),   value(variable((N,A)),true),   0).
h2(N,A,B,0) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), 0).
econ(C,X,0) :- numval(variable(("economy",C)), X, 0).

#show occurs/2.
#show desc/2.

#program step(t).
% canonical projections (@canon defined in control.lp's script block)
occ1(@canon(N),A,t)       :- occurs(action((N,A)), t).
occ2(@canon(N),A,B,t)     :- occurs(action((N,A,B)), t).
occ3(@canon(N),A,B,C,t)   :- occurs(action((N,A,B,C)), t).
occ4(@canon(N),A,B,C,D,t) :- occurs(action((N,A,B,C,D)), t).

beatname(N,t) :- occ1(N,_,t).
beatname(N,t) :- occ2(N,_,_,t).
beatname(N,t) :- occ3(N,_,_,_,t).
beatname(N,t) :- occ4(N,_,_,_,_,t).

h1(N,A,t)   :- holds(variable((N,A)),   value(variable((N,A)),true),   t).
h2(N,A,B,t) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), t).
econ(C,X,t) :- numval(variable(("economy",C)), X, t).
