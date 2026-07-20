%% coher.lp -- the coherence family: no bolts from the blue.
%%
%% Serious moves need a relationship or a recent interaction behind
%% them; conciliation needs a source of pressure (conceding to a
%% country that never demanded, threatened or squeezed is a bolt
%% too); a campaign -- a second unprovoked serious move against the
%% same country -- needs an adversarial stake behind it or it is
%% theater; and a story is one telling, not an anthology: every beat
%% either follows from an earlier beat's consequences or starts a
%% thread it pays for, so by the budget a story carries at most one
%% side plot. (The conciliatory mirror -- why would they SETTLE? --
%% is motive.lp's business.)

#const b_coher    = 6.


#defined lvlf/2.

%% ========================================================================
#program step(t).

%% ---- coher: no bolts from the blue ------------------------------------
relprev(S,T,t) :- h2("hostile",S,T,t-1).     relprev(S,T,t) :- h2("tense",S,T,t-1).
relprev(S,T,t) :- h2("in_conflict",S,T,t-1). relprev(S,T,t) :- h2("sanctions",S,T,t-1).
relprev(S,T,t) :- h2("talks",S,T,t-1).       relprev(S,T,t) :- h2("partners",S,T,t-1).
relprev(S,T,t) :- h2("allied",S,T,t-1).      relprev(S,T,t) :- h2("mobilized",S,T,t-1).
relprev(S,T,t) :- h2("dependent",S,T,t-1).   relprev(S,T,t) :- h2("adjacent",S,T,t-1).
relprev(S,T,t) :- h2("aid",S,T,t-1).         relprev(S,T,t) :- h2("occupies",S,T,t-1).
relsymprev(S,T,t) :- relprev(S,T,t).  relsymprev(S,T,t) :- relprev(T,S,t).

implaus(coher, bolt(N,S,T), t, 8) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 1,
    not relsymprev(S,T,t), not recentb(S,T,t).

% conciliation needs a source of pressure: conceding to a country that
% never demanded, threatened, or squeezed is a bolt from the blue too
concil("concede_demand"). concil("yield_to_pressure").
pressed(S,T,t) :- dyad(N,T,S,TT), lvlf(N,L), L >= 2, TT < t.
pressed(S,T,t) :- h2("sanctions",T,S,t-1).
pressed(S,T,t) :- h2("hostile",T,S,t-1).
pressed(S,T,t) :- h2("in_conflict",T,S,t-1).
pressed(S,T,t) :- h2("mobilized",T,S,t-1).
implaus(coher, capitulation(S,T), t, 8) :-
    occ2(N,S,T,t), concil(N), country(S), country(T), not pressed(S,T,t).

% campaigns need stakes: one unprovoked serious move may be posturing,
% a second against the same country is a campaign — and a campaign
% with no adversarial stake behind it and no provocation is theater
campaign(S,T,t) :- dyad(N2,S,T,t), lvlf(N2,L2), L2 >= 2,
                   dyad(N1,S,T,TT), TT < t, lvlf(N1,L1), L1 >= 2.
implaus(coher, groundless_campaign(S,T), t, 7) :-
    campaign(S,T,t), not advStake(S,T), not pressed(S,T,t).

%% ========================================================================
#program check(t).

% coher: a story is one telling, not an anthology — every beat either
% follows from an earlier beat's consequences (grounded: it reads a
% mark an earlier beat left) or starts a new thread. The opener is
% free; every further thread-start pays, so by the budget a story
% carries at most one side plot
firstBeat(TF) :- query(t), TF = #min{ TT : acted(TT) }.
implaus(coher, loose_thread(TT), TT, 4) :-
    query(t), acted(TT), not grounded(TT), firstBeat(TF), TT > TF.

:- query(t), #sum{ W,R,TT : implaus(coher,R,TT,W)    } > b_coher.
