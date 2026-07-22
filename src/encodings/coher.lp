%% coher.lp -- realism family: no unprovoked hostility.
%%
%% What it prices:
%%   bolt                 a serious move between two countries with
%%                        no prior relationship and no recent contact
%%   capitulation         conceding to a country that never demanded,
%%                        threatened, or squeezed
%%   groundless_campaign  a SECOND serious move against the same
%%                        target with no stake and no provocation
%%   loose_thread         a beat that starts a new story thread
%%                        instead of following from an earlier beat
%%                        (the opener is free; each further thread
%%                        start pays, so a story affords at most one
%%                        side plot)
%%
%% The conciliatory mirror image ("why would they SETTLE?") is
%% motive.lp's business. Budget: b_coher.

#const b_coher    = 6.


#defined escalationLevel/2.
#defined premiseCampaign/2.

%% ========================================================================
#program step(t).

%% ---- coher: no bolts from the blue ------------------------------------
hadRelation(S,T,t) :- holds2("hostile",S,T,t-1).     hadRelation(S,T,t) :- holds2("tense",S,T,t-1).
hadRelation(S,T,t) :- holds2("in_conflict",S,T,t-1). hadRelation(S,T,t) :- holds2("sanctions",S,T,t-1).
hadRelation(S,T,t) :- holds2("talks",S,T,t-1).       hadRelation(S,T,t) :- holds2("partners",S,T,t-1).
hadRelation(S,T,t) :- holds2("allied",S,T,t-1).      hadRelation(S,T,t) :- holds2("mobilized",S,T,t-1).
hadRelation(S,T,t) :- holds2("dependent",S,T,t-1).   hadRelation(S,T,t) :- holds2("adjacent",S,T,t-1).
hadRelation(S,T,t) :- holds2("aid",S,T,t-1).         hadRelation(S,T,t) :- holds2("occupies",S,T,t-1).
hadRelationEitherWay(S,T,t) :- hadRelation(S,T,t).  hadRelationEitherWay(S,T,t) :- hadRelation(T,S,t).

implausibility(coher, bolt(N,S,T), t, 8) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 1,
    not hadRelationEitherWay(S,T,t), not recentlyInteracted(S,T,t).

% conciliation needs a source of pressure: conceding to a country that
% never demanded, threatened, or squeezed is a bolt from the blue too.
% The symmetric ladder states (hostile, in_conflict) count ONLY as
% they stood at the window's open: the domain writes them both ways,
% so a mover's own threat would otherwise manufacture the "pressure"
% that licenses its own campaign -- one bare threat at beat 1 and
% the rest of the blitz reads as provoked. Pressure made on stage
% must come from the counterpart's own beats (the told clause) or
% the directional fluents it alone controls (its sanctions, its
% massed forces) -- and those license only while LIVE (motive.lp's
% liveMark): a squeeze the pair's own settlement stepped over
% provokes nothing
concessionClass("concede_demand"). concessionClass("yield_to_pressure").
pressed(S,T,t) :- dyad(N,T,S,TT), escalationLevel(N,L), L >= 2, TT < t.
pressed(S,T,t) :- liveMark("sanctions",T,S,t-1).
pressed(S,T,t) :- holds2("hostile",T,S,0).
pressed(S,T,t) :- holds2("in_conflict",T,S,0).
pressed(S,T,t) :- liveMark("mobilized",T,S,t-1).
implausibility(coher, capitulation(S,T), t, 8) :-
    event2(N,S,T,t), concessionClass(N), country(S), country(T), not pressed(S,T,t).

% campaigns need stakes: one unprovoked serious move may be posturing,
% a second against the same country is a campaign — and a campaign
% with no adversarial stake behind it and no provocation is theater
campaign(S,T,t) :- dyad(N2,S,T,t), escalationLevel(N2,L2), L2 >= 2,
                   dyad(N1,S,T,TT), TT < t, escalationLevel(N1,L1), L1 >= 2.
% ...unless a stated premise supplies the stake the record cannot
% see (assume.lp's hidden_grievance / domestic_hardening): the
% campaign then reads as the premise's arc, confessed up front
implausibility(coher, groundless_campaign(S,T), t, 7) :-
    campaign(S,T,t), not adversarialStake(S,T), not pressed(S,T,t),
    not premiseCampaign(S,T).

%% ========================================================================
#program check(t).

% coher: a story is one telling, not an anthology — every beat either
% follows from an earlier beat's consequences (grounded: it reads a
% mark an earlier beat left) or starts a new thread. The opener is
% free; every further thread-start pays, so by the budget a story
% carries at most one side plot
firstBeat(TF) :- query(t), TF = #min{ TT : acted(TT) }.
implausibility(coher, loose_thread(TT), TT, 4) :-
    query(t), acted(TT), not grounded(TT), firstBeat(TF), TT > TF.

:- query(t), #sum{ W,R,TT : implausibility(coher,R,TT,W)    } > b_coher.
