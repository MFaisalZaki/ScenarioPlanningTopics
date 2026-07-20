%% doctrine.lp -- the IR-theory family: priors the record cannot see.
%%
%% Ripeness (peace between two healthy economies is early), audience
%% costs (climbing down from your own threat unhurt), abandonment
%% (walking out on an ally at war), gunboat restraint (a status quo
%% major power does not leap to war without even sanctions first).
%% Small, opinionated, and cheap to retire piecewise if a prior
%% offends.

#const b_doctrine = 8.


#defined lvlf/2.

%% ========================================================================
#program step(t).

%% ---- doctrine: IR-theory priors -----------------------------------------
implaus(doctrine, unripe_peace(S,T), t, 3) :-
    occ2("ceasefire",S,T,t), econ(S,XS,t-1), econ(T,XT,t-1), XS >= 4, XT >= 4.

climb(S,T,t) :- occ2("concede_demand",S,T,t).
climb(S,T,t) :- occ2("deescalate",S,T,t).
hurt(S,TT,t) :- econ(S,X1,TT), econ(S,X2,t-1), X2 < X1.
% the climbed-down-from move is any public escalatory word — a
% threat, a demand, an ultimatum: Fearon's audience holds leaders to
% all of them (demand-then-fold two beats later, unhurt and
% uninformed, priced like the threat case it always was)
loudTalk(S,T,TT) :- occ2("threaten",S,T,TT).
loudTalk(S,T,TT) :- occ2("demand",S,T,TT).
loudTalk(S,T,TT) :- occ2("press_demands",S,T,TT).
implaus(doctrine, audience_cost(S,T), t, 5) :-
    climb(S,T,t), loudTalk(S,T,TT), TT >= t-3, TT < t, not hurt(S,TT,t).

implaus(doctrine, abandonment(A,B), t, 4) :-
    occ2("renounce_alliance",A,B,t), h2("in_conflict",B,C,t-1).
implaus(doctrine, abandonment(A,B), t, 4) :-
    occ3("defect_to",A,B,C,t), h2("in_conflict",B,D,t-1).

implaus(doctrine, gunboat(N,S,T), t, 4) :-
    dyad(N,S,T,t), lvlf(N,4),
    h1("major_power",S,t-1), not h1("revisionist",S,t-1),
    not h2("sanctions",S,T,t-1).

%% ========================================================================
#program check(t).

:- query(t), #sum{ W,R,TT : implaus(doctrine,R,TT,W) } > b_doctrine.
