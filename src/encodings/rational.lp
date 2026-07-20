%% rational.lp -- the actor-consistency family: no own goals.
%%
%% Kicking a country already on the floor, punishing a concession
%% just extracted, lurching to war against a counterpart who just
%% capitulated, recovering an economy mid-war, aid flowing up the
%% economy gradient, coercing the relationship your own stakes play
%% for, surrendering leverage while the stake it pressed for stands
%% unmet, moving the world against your own stake, funding the war
%% on your own friend -- each is priced as the act of an actor who
%% has forgotten what it wants.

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
    occ3("arm_ally",S,T,P,t),     econ(S,XS,t-1), econ(T,XT,t-1), XS+3 <= XT.

% funding the war on your own friend: third-party war support, read
% against the SUPPORTER'S own book on the adversary -- the condemner-
% victim guard's species, on the funder-enemy axis. The domain guards
% the supporter-beneficiary side (partnership, the gradient); nothing
% reads what the supporter holds with the country the front points
% AT: a declared stake, the record's warm channel, a standing
% partnership or alliance, aid already flowing. Each told alignment
% prices separately -- one thin tie is an eccentricity the analyst
% may tell (5 <= 6), a stake AND a warm record are a pattern (10 > 6:
% China does not bankroll the war on Iran). Standing enmity with the
% adversary silences the charge: a foe's foe is fair to fund against
warSupport(S,U,t) :- occ3("sustain_ally",S,T,U,t).
warSupport(S,U,t) :- occ3("arm_ally",S,T,U,t).
warSupport(S,U,t) :- occ3("back_ally",S,U,T,t).
warSupport(S,U,t) :- occ4("join_war",S,U,T,P,t).
crossAligned(S,U,stake,t)  :- warSupport(S,U,t), stakeWith(S,U).
crossAligned(S,U,warmth,t) :- warSupport(S,U,t), momentum(S,U).
crossAligned(S,U,tie,t)    :- warSupport(S,U,t), h2("partners",S,U,t-1).
crossAligned(S,U,tie,t)    :- warSupport(S,U,t), h2("allied",S,U,t-1).
crossAligned(S,U,patron,t) :- warSupport(S,U,t), h2("aid",S,U,t-1).
crossAligned(S,U,patron,t) :- warSupport(S,U,t), h2("aid",U,S,t-1).
implaus(rational, cross_purposes(S,U,K), t, 5) :-
    crossAligned(S,U,K,t), not foe(S,U,t).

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
