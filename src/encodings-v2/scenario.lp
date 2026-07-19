%% scenario.lp -- structural layer over the compiled task facts.
%% Loads alongside problem.lp; never edits compiled facts.

% @canon supplied by driver.py grounding context

#program base.
#defined param/2.   #defined budget/2.  #defined implaus/4.
#defined event/3.   #defined occurs/2.  #defined acted/1.  #defined stopped/1.
#defined fwf/2.     #defined lvlf/2.    #defined dyad_exempt/1.

%% ---------------------------------------------------------------------------
%% AUDIT FIX: closed-world completion of the initial state.
%% The compiled facts list only true-valued initial atoms, but preconditions
%% frequently require explicit `false` values (mobilize needs mobilized=false,
%% form_alliance needs allied=false, ...). Without this rule most of the
%% action space is unreachable from t=1.
%% ---------------------------------------------------------------------------
holds(V, value(V,false), 0) :-
    variable(V), not initialState(V, value(V,true)), not numVariable(V).

country(C) :- has(C, type("country")).

% fluent projections at t=0 (readable shorthands for criteria rules)
h1(N,A,0)   :- holds(variable((N,A)),   value(variable((N,A)),true),   0).
h2(N,A,B,0) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), 0).
econ(C,X,0) :- numval(variable(("economy",C)), X, 0).

% schemas whose first two arguments are NOT an (actor, target) country pair
dyad_exempt("mediate").  dyad_exempt("mediate_conflict").  dyad_exempt("divert").

#show implaus/4.
#show econ/3.
#show acted/1.
#show event/3.

%% ---------------------------------------------------------------------------
#program step(t).

% canonical occurrence projections (variant suffixes stripped)
occ1(@canon(N),A,t)       :- occurs(action((N,A)), t).
occ2(@canon(N),A,B,t)     :- occurs(action((N,A,B)), t).
occ3(@canon(N),A,B,C,t)   :- occurs(action((N,A,B,C)), t).
occ4(@canon(N),A,B,C,D,t) :- occurs(action((N,A,B,C,D)), t).

beatname(N,t) :- occ1(N,_,t).
beatname(N,t) :- occ2(N,_,_,t).
beatname(N,t) :- occ3(N,_,_,_,t).
beatname(N,t) :- occ4(N,_,_,_,_,t).

involved(A,t) :- occ1(_,A,t).
involved(A,t) :- occ2(_,A,_,t).     involved(B,t) :- occ2(_,_,B,t).
involved(A,t) :- occ3(_,A,_,_,t).   involved(B,t) :- occ3(_,_,B,_,t).
involved(C,t) :- occ3(_,_,_,C,t).
involved(A,t) :- occ4(_,A,_,_,_,t). involved(B,t) :- occ4(_,_,B,_,_,t).
involved(C,t) :- occ4(_,_,_,C,_,t). involved(D,t) :- occ4(_,_,_,_,D,t).

% directed dyad (acting country -> target country) for standard schemas
dyad(N,S,T,t) :- occ2(N,S,T,t), country(S), country(T), not dyad_exempt(N).
dyad(N,S,T,t) :- occ3(N,S,T,_,t), country(S), country(T), not dyad_exempt(N).
% join_war(X,S,T,P): X enters the war AGAINST S (audited via postconditions)
dyad("join_war",X,S,t) :- occ4("join_war",X,S,_,_,t).

% fluent projections
h1(N,A,t)   :- holds(variable((N,A)),   value(variable((N,A)),true),   t).
h2(N,A,B,t) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), t).
econ(C,X,t) :- numval(variable(("economy",C)), X, t).

% symmetric pair-interaction memory over a 3-beat window
touch(S,T,t)   :- involved(S,t), involved(T,t), S != T, country(S), country(T).
recentb(S,T,t) :- touch(S,T,TT), TT < t, TT >= t-3.

% story shape: a silent beat ends the story (silence is absorbing)
:- acted(t), stopped(t-1), t > 1.

%% ---------------------------------------------------------------------------
#program check(t).

% length window: absorbing stop makes acted(K) equivalent to length >= K
:- query(t), param(min_len,K), not acted(K).
:- query(t), param(max_len,K), K < t, acted(K+1).

% per-family plausibility budgets (hard ceilings; families never trade off)
:- query(t), budget(F,B), #sum{ W,R,TT : implaus(F,R,TT,W) } > B.
