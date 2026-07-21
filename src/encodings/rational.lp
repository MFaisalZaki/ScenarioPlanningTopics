%% rational.lp -- realism family: actors act in their own interest.
%%
%% What it prices:
%%   kick_when_down        a war-level move on an economically
%%                         ruined target
%%   punish_concession     punishing a concession just extracted
%%   lurch                 going to war with a counterpart who just
%%                         capitulated
%%   wartime_recovery      rebuilding the economy while at war
%%   upstream_aid          aid flowing from a clearly weaker economy
%%                         to a clearly stronger one
%%   cross_purposes        funding the war on a country you have a
%%                         stake in, a warm record with, or ties to
%%   coerce_stake          coercing the very relationship your own
%%                         stakes play for
%%   leverage_for_nothing  lifting your own sanctions while the
%%                         demand they pressed is still unmet
%%   own_goal              moving the world against your own stake
%%
%% Budget: b_rational.

#const b_rational = 6.

%% ========================================================================
#program step(t).

%% ---- rational: actor consistency ---------------------------------------
implausibility(rational, kick_when_down(N,S,T), t, 5) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 3, economy(T,X,t-1), X <= 0.

implausibility(rational, punish_concession(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2,
    event2("concede_demand",T,S,TT), TT >= t-2, TT < t.

capitulated(S,T,t) :- event2("concede_demand",S,T,t).
capitulated(S,T,t) :- event2("surrender",S,T,t).
implausibility(rational, lurch(S,T), t, 6) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 3, capitulated(S,T,TT), TT >= t-2, TT < t.

implausibility(rational, wartime_recovery(C), t, 2) :-
    event1("recover",C,t), holds2("in_conflict",C,B,t-1).

% patronage flows downhill: aid from a plainly weaker economy to a
% plainly stronger one has no rational sender
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event2("provide_aid",S,T,t),    economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event3("sustain_ally",S,T,P,t), economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event3("arm_ally",S,T,P,t),     economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.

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
warSupport(S,U,t) :- event3("sustain_ally",S,T,U,t).
warSupport(S,U,t) :- event3("arm_ally",S,T,U,t).
warSupport(S,U,t) :- event3("back_ally",S,U,T,t).
warSupport(S,U,t) :- event4("join_war",S,U,T,P,t).
crossAligned(S,U,stake,t)  :- warSupport(S,U,t), affiliativeStake(S,U).
crossAligned(S,U,warmth,t) :- warSupport(S,U,t), momentum(S,U).
crossAligned(S,U,tie,t)    :- warSupport(S,U,t), holds2("partners",S,U,t-1).
crossAligned(S,U,tie,t)    :- warSupport(S,U,t), holds2("allied",S,U,t-1).
crossAligned(S,U,patron,t) :- warSupport(S,U,t), holds2("aid",S,U,t-1).
crossAligned(S,U,patron,t) :- warSupport(S,U,t), holds2("aid",U,S,t-1).
implausibility(rational, cross_purposes(S,U,K), t, 5) :-
    crossAligned(S,U,K,t), not foe(S,U,t).

% coercing the relationship you play for: an unprovoked serious move
% against a country whose good relations are your own stated stake
implausibility(rational, coerce_stake(S,T), t, 5) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, affiliativeStake(S,T), not pressed(S,T,t).

% surrendering leverage: S lifts its own package on T while the stake
% the package was pressing for — S's own solo-fluent motive about T —
% is still unmet. Relief FOR reform (reward_reform) never fires this:
% it requires the stake already served
reliefBeat(S,T,t) :- event3("deescalate_relief",S,T,P,t).
reliefBeat(S,T,t) :- event3("lift_sanctions",S,T,P,t).
implausibility(rational, leverage_for_nothing(S,T), t, 5) :-
    reliefBeat(S,T,t), motive(S, variable((F,T)), W), W > 0,
    not holds(variable((F,T)), value(variable((F,T)),true), t).

% an own goal: one action per beat means the beat's actor owns every
% state change of the beat — charge whoever moves the world against
% their own stake, proportional to the stake
stakeLost(C,V,t) :- motive(C,V,W), W > 0,
    holds(V, value(V,true), t-1), not holds(V, value(V,true), t).
stakeLost(C,V,t) :- motive(C,V,W), W < 0,
    not holds(V, value(V,true), t-1), holds(V, value(V,true), t).
implausibility(rational, own_goal(C,V), t, WW) :-
    stakeLost(C,V,t), actor(C,t), motive(C,V,W), WW = |W|/5.

%% ========================================================================
#program check(t).

:- query(t), #sum{ W,R,TT : implausibility(rational,R,TT,W) } > b_rational.
