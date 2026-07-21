%% doctrine.lp -- realism family: IR-theory priors the record cannot
%% show. Small and opinionated; easy to retire piecewise if a prior
%% offends.
%%
%% What it prices:
%%   unripe_peace   a ceasefire between two healthy economies
%%                  (ripeness: nobody settles who is not hurting)
%%   audience_cost  climbing down from your own recent threat or
%%                  demand without having been hurt in the meantime
%%   abandonment    renouncing or defecting from an ally while that
%%                  ally is at war
%%   gunboat        a status-quo major power leaping to war without
%%                  even sanctions first
%%
%% Budget: b_doctrine.

#const b_doctrine = 8.


#defined escalationLevel/2.

%% ========================================================================
#program step(t).

%% ---- doctrine: IR-theory priors -----------------------------------------
implausibility(doctrine, unripe_peace(S,T), t, 3) :-
    event2("ceasefire",S,T,t), economy(S,XS,t-1), economy(T,XT,t-1), XS >= 4, XT >= 4.

climbDown(S,T,t) :- event2("concede_demand",S,T,t).
climbDown(S,T,t) :- event2("deescalate",S,T,t).
hurt(S,TT,t) :- economy(S,X1,TT), economy(S,X2,t-1), X2 < X1.
% the climbed-down-from move is any public escalatory word — a
% threat, a demand, an ultimatum: Fearon's audience holds leaders to
% all of them (demand-then-fold two beats later, unhurt and
% uninformed, priced like the threat case it always was)
loudTalk(S,T,TT) :- event2("threaten",S,T,TT).
loudTalk(S,T,TT) :- event2("demand",S,T,TT).
loudTalk(S,T,TT) :- event2("press_demands",S,T,TT).
implausibility(doctrine, audience_cost(S,T), t, 5) :-
    climbDown(S,T,t), loudTalk(S,T,TT), TT >= t-3, TT < t, not hurt(S,TT,t).

implausibility(doctrine, abandonment(A,B), t, 4) :-
    event2("renounce_alliance",A,B,t), holds2("in_conflict",B,C,t-1).
implausibility(doctrine, abandonment(A,B), t, 4) :-
    event3("defect_to",A,B,C,t), holds2("in_conflict",B,D,t-1).

implausibility(doctrine, gunboat(N,S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,4),
    holds1("major_power",S,t-1), not holds1("revisionist",S,t-1),
    not holds2("sanctions",S,T,t-1).

%% ========================================================================
#program check(t).

:- query(t), #sum{ W,R,TT : implausibility(doctrine,R,TT,W) } > b_doctrine.
