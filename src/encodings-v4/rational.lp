%% rational.lp -- the actor-consistency family: no own goals.
%%
%% Kicking a country already on the floor, punishing a concession
%% just extracted, lurching to war against a counterpart who just
%% capitulated, recovering an economy mid-war, aid flowing up the
%% economy gradient, coercing the relationship your own stakes play
%% for, surrendering leverage while the stake it pressed for stands
%% unmet, moving the world against your own stake -- each is priced
%% as the act of an actor who has forgotten what it wants.

#const b_rational = 6.

%% ========================================================================
#program step(t).

%% ---- rational: actor consistency ---------------------------------------
implaus(rational, kick_when_down(N,S,T), t, 5) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 3, econ(T,X,t-1), X <= 0.

implaus(rational, punish_concession(S,T), t, 4) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 2,
    occ2("concede_demand",T,S,TT), TT >= t-2, TT < t.

capit(S,T,t) :- occ2("concede_demand",S,T,t).
capit(S,T,t) :- occ2("surrender",S,T,t).
implaus(rational, lurch(S,T), t, 6) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 3, capit(S,T,TT), TT >= t-2, TT < t.

implaus(rational, wartime_recovery(C), t, 2) :-
    occ1("recover",C,t), h2("in_conflict",C,B,t-1).

% patronage flows downhill: aid from a plainly weaker economy to a
% plainly stronger one has no rational sender
implaus(rational, upstream_aid(S,T), t, 7) :-
    occ2("provide_aid",S,T,t),    econ(S,XS,t-1), econ(T,XT,t-1), XS+3 <= XT.
implaus(rational, upstream_aid(S,T), t, 7) :-
    occ3("sustain_ally",S,T,P,t), econ(S,XS,t-1), econ(T,XT,t-1), XS+3 <= XT.
implaus(rational, upstream_aid(S,T), t, 7) :-
    occ2("arm_ally",S,T,t),       econ(S,XS,t-1), econ(T,XT,t-1), XS+3 <= XT.

% coercing the relationship you play for: an unprovoked serious move
% against a country whose good relations are your own stated stake
implaus(rational, coerce_stake(S,T), t, 5) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 2, stakeWith(S,T), not pressed(S,T,t).

% surrendering leverage: S lifts its own package on T while the stake
% the package was pressing for — S's own solo-fluent motive about T —
% is still unmet. Relief FOR reform (reward_reform) never fires this:
% it requires the stake already served
reliefBeat(S,T,t) :- occ3("deescalate_relief",S,T,P,t).
reliefBeat(S,T,t) :- occ3("lift_sanctions",S,T,P,t).
implaus(rational, leverage_for_nothing(S,T), t, 5) :-
    reliefBeat(S,T,t), motive(S, variable((F,T)), W), W > 0,
    not holds(variable((F,T)), value(variable((F,T)),true), t).

% an own goal: one action per beat means the beat's actor owns every
% state change of the beat — charge whoever moves the world against
% their own stake, proportional to the stake
stakeLost(C,V,t) :- motive(C,V,W), W > 0,
    holds(V, value(V,true), t-1), not holds(V, value(V,true), t).
stakeLost(C,V,t) :- motive(C,V,W), W < 0,
    not holds(V, value(V,true), t-1), holds(V, value(V,true), t).
implaus(rational, own_goal(C,V), t, WW) :-
    stakeLost(C,V,t), actor(C,t), motive(C,V,W), WW = |W|/5.

%% ========================================================================
#program check(t).

:- query(t), #sum{ W,R,TT : implaus(rational,R,TT,W) } > b_rational.
