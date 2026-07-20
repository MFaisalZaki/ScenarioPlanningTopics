%% criteria.lp -- plausibility criteria, family-tagged, reified as
%%   implaus(Family, Reason, Timestep, Weight)
%% Families: freq | coher | rational | dynam | doctrine
%% Weights are ordinal (1 mild / 2-4 notable / 5-8 severe), tuned by probing.
%% Every fired criterion is visible in the answer set = per-scenario audit trail.

#program base.

%% ------------------------- taxonomies --------------------------------------
% escalation-ladder level (only levels >= 1 listed; unlisted = level 0)
lvlf("attack",4).  lvlf("strike",4).   lvlf("offensive",4).  lvlf("occupy",4).
lvlf("join_war",4). lvlf("liberate",4). lvlf("crush_uprising",4).
lvlf("skirmish",3).
lvlf("impose_sanctions",2). lvlf("sanction_dependent",2). lvlf("sanction_supplier",2).
lvlf("threaten",2). lvlf("demand",2).  lvlf("mobilize",2). lvlf("arm_ally",2).
lvlf("cut_aid",2).  lvlf("expel_diplomats",2). lvlf("crackdown",2).
lvlf("exploit_occupation",2).
lvlf("reject_mediation",1). lvlf("renounce_alliance",1). lvlf("backslide",1).
lvlf("defect_to",1). lvlf("divert",1).

% frequency cost = base-rate rarity of the event class (unlisted = free)
fwf("government_falls",8).
fwf("join_war",6).       fwf("surrender",6).
fwf("strike",5).         fwf("occupy",5).    fwf("defect_to",5).
fwf("crush_uprising",5).
fwf("attack",4).         fwf("liberate",4).
fwf("offensive",3).      fwf("rise_up",3).   fwf("renounce_alliance",3).
fwf("skirmish",2).       fwf("crackdown",2). fwf("backslide",2).
fwf("exploit_occupation",2). fwf("sanction_dependent",2). fwf("sanction_supplier",2).
fwf("impose_sanctions",1). fwf("threaten",1). fwf("demand",1). fwf("mobilize",1).
fwf("arm_ally",1). fwf("cut_aid",1). fwf("expel_diplomats",1). fwf("protest",1).
fwf("reject_mediation",1). fwf("divert",1). fwf("withdraw",1).

%% ---------------------------------------------------------------------------
#program step(t).

%% ---- family: freq (base rates) ---------------------------------------------
implaus(freq, base_rate(N), t, W) :- beatname(N,t), fwf(N,W).

%% ---- family: coher (no bolts from the blue) --------------------------------
% standing relation between two countries, evaluated at the previous beat
relprev(S,T,t) :- h2("hostile",S,T,t-1).     relprev(S,T,t) :- h2("tense",S,T,t-1).
relprev(S,T,t) :- h2("in_conflict",S,T,t-1). relprev(S,T,t) :- h2("sanctions",S,T,t-1).
relprev(S,T,t) :- h2("talks",S,T,t-1).       relprev(S,T,t) :- h2("partners",S,T,t-1).
relprev(S,T,t) :- h2("allied",S,T,t-1).      relprev(S,T,t) :- h2("mobilized",S,T,t-1).
relprev(S,T,t) :- h2("dependent",S,T,t-1).   relprev(S,T,t) :- h2("adjacent",S,T,t-1).
relprev(S,T,t) :- h2("aid",S,T,t-1).         relprev(S,T,t) :- h2("occupies",S,T,t-1).
relsymprev(S,T,t) :- relprev(S,T,t).  relsymprev(S,T,t) :- relprev(T,S,t).

% a hostile-side act (level >= 1) toward a country with no standing relation
% in either direction and no interaction in the last three beats
implaus(coher, bolt(N,S,T), t, 8) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 1,
    not relsymprev(S,T,t), not recentb(S,T,t).

%% ---- family: rational (actor consistency) ----------------------------------
% piling onto a collapsed state (economy already at or below zero)
implaus(rational, kick_when_down(N,S,T), t, 5) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 3, econ(T,X,t-1), X <= 0.

% punishing a concession you just extracted
implaus(rational, punish_concession(S,T), t, 4) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 2,
    occ2("concede_demand",T,S,TT), TT >= t-2, TT < t.

% capitulate then aggress against the same party within two beats
capit(S,T,t) :- occ2("concede_demand",S,T,t).
capit(S,T,t) :- occ2("surrender",S,T,t).
implaus(rational, lurch(S,T), t, 6) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 3, capit(S,T,TT), TT >= t-2, TT < t.

% economic recovery drive in the middle of one's own war
implaus(rational, wartime_recovery(C), t, 2) :-
    occ1("recover",C,t), h2("in_conflict",C,B,t-1).

%% ---- family: dynam (escalation shape) ---------------------------------------
% kinetic act on a pair not at war, with no coercive prelude at any earlier
% beat and no standing mobilization/sanctions: a ladder jump
prelude(S,T,t) :- dyad(N,S,T,TT), lvlf(N,L2), L2 >= 2, TT < t.
prelude(S,T,t) :- h2("mobilized",S,T,t-1).
prelude(S,T,t) :- h2("sanctions",S,T,t-1).
implaus(dynam, ladder_jump(N,S,T), t, 5) :-
    dyad(N,S,T,t), lvlf(N,4),
    not h2("in_conflict",S,T,t-1), not prelude(S,T,t).

% de-escalate then re-escalate the same dyad within two beats
deesc(S,T,t) :- occ2("deescalate",S,T,t).
deesc(S,T,t) :- occ2("ceasefire",S,T,t).
deesc(S,T,t) :- occ2("demobilize",S,T,t).
deesc(S,T,t) :- occ3("deescalate_relief",S,T,P,t).
deesc(S,T,t) :- occ3("lift_sanctions",S,T,P,t).
implaus(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 2, deesc(S,T,TT), TT >= t-2, TT < t.

% breaking a truce agreed within the last three beats (heavier than flip-flop)
cease_between(S,T,t) :- occ2("ceasefire",S,T,t).
cease_between(S,T,t) :- occ2("ceasefire",T,S,t).
implaus(dynam, truce_broken(S,T), t, 6) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 3, cease_between(S,T,TT), TT >= t-3, TT < t.

% the same ground action twice in a row (campaign-style acts exempt)
sameact(t) :- occurs(A,t), occurs(A,t-1).
implaus(dynam, stutter(N), t, 2) :-
    sameact(t), beatname(N,t),
    N != "recover", N != "sustain_ally", N != "offensive".

% war declared one beat, peace the next: conflicts have dwell time
conflict_started(S,T,t) :- h2("in_conflict",S,T,t), not h2("in_conflict",S,T,t-1).
implaus(dynam, blitz_peace(S,T), t, 3) :-
    cease_between(S,T,t), conflict_started(S,T,TT), TT >= t-1, TT < t.

%% ---- family: doctrine (IR-theory priors) -----------------------------------
% Zartman ripeness: a ceasefire without a mutually hurting stalemate
implaus(doctrine, unripe_peace(S,T), t, 3) :-
    occ2("ceasefire",S,T,t), econ(S,XS,t-1), econ(T,XT,t-1), XS >= 4, XT >= 4.

% Fearon audience costs: threaten, then climb down unscathed within three beats
climb(S,T,t) :- occ2("concede_demand",S,T,t).
climb(S,T,t) :- occ2("deescalate",S,T,t).
hurt(S,TT,t) :- econ(S,X1,TT), econ(S,X2,t-1), X2 < X1.
implaus(doctrine, audience_cost(S,T), t, 5) :-
    climb(S,T,t), occ2("threaten",S,T,TT), TT >= t-3, TT < t, not hurt(S,TT,t).

% alliance abandonment: walking out on an ally who is currently at war
implaus(doctrine, abandonment(A,B), t, 4) :-
    occ2("renounce_alliance",A,B,t), h2("in_conflict",B,C,t-1).
implaus(doctrine, abandonment(A,B), t, 4) :-
    occ3("defect_to",A,B,C,t), h2("in_conflict",B,D,t-1).

% status-quo major powers sanction before they shoot
implaus(doctrine, gunboat(N,S,T), t, 4) :-
    dyad(N,S,T,t), lvlf(N,4),
    h1("major_power",S,t-1), not h1("revisionist",S,t-1),
    not h2("sanctions",S,T,t-1).

%% ---- interestingness events (consumed by the foresight objective) ----------
event(regime_change(G),    t, 4) :- occ2("government_falls",G,P,t).
event(peace_deal(S,T),     t, 3) :- occ2("ceasefire",S,T,t), h2("in_conflict",S,T,t-1).
event(realignment(A,C),    t, 3) :- occ3("defect_to",A,B,C,t).
event(capitulation(S,T),   t, 3) :- occ2("surrender",S,T,t).
event(liberation(S,T),     t, 3) :- occ2("liberate",S,T,t).
% first onset per (ordered) pair only: re-declared wars score nothing,
% which closes the truce-break -> new-war event-farming loop
prior_war(S,T,t) :- conflict_started(S,T,TT), TT < t.
event(new_war(S,T),        t, 2) :- conflict_started(S,T,t), S < T,
                                    not prior_war(S,T,t).
event(uprising_starts(P,G),t, 2) :- occ2("rise_up",P,G,t).
event(occupation(S,T),     t, 2) :- occ3("occupy",S,T,P,t).
event(withdrawal(S,T),     t, 2) :- occ2("withdraw",S,T,t).

%% ---------------------------------------------------------------------------
#program check(t).
% foresight objective: reach notable states (inactive unless profile sets it)
#maximize{ W,E,TT : event(E,TT,W), param(maximize_events,1) }.
