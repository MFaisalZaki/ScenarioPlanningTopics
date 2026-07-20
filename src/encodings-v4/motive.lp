%% motive.lp -- conciliation needs a driver (the sixth family: motive).
%%
%% generate.lp's coherence family guards one direction only: bolts,
%% campaigns and capitulations are all ESCALATORY mysteries. The
%% conciliatory register -- negotiate, deescalate, lift sanctions,
%% forge ties, mediate -- pays nothing, and the cast and breadth
%% objectives farm exactly those beats: a story of relation flips no
%% reader can answer "why now?" for. This family is the cooperative
%% mirror of the bolt rule: NO THAW FROM NOWHERE. A conciliatory beat
%% must have a DRIVER the reader could point to, or it pays.
%%
%% What counts as a driver (any one suffices; all are #shown as
%% drivenBy/2, so the renderer can finally SAY why a beat happens).
%% Deliberately NOT a driver: the beat's own precondition. Standing
%% hostility is what a deescalation CHANGES, a standing package is
%% what a lift LIFTS -- "they were hostile" answers "could they?",
%% never "why now?". The drivers below are all facts BEYOND the
%% fluents the action consumes:
%%   told_pressure / own_campaign
%%                   the dispute escalated ON STAGE -- a told
%%                   coercive beat (ladder level 2+) on the pair:
%%                   the counterpart's pressure is answered, the
%%                   mover's own campaign is wound down (one
%%                   license, two spoken names)
%%   under_sanctions / gunpoint
%%                   the counterpart's material pressure stands on
%%                   the MOVER -- its sanctions, its forces massed:
%%                   the mover settles because holding out costs
%%   stake           either side is playing for the relationship
%%                   (stakeWith -- the window's GKG/curated motives):
%%                   the thaw serves a told interest
%%   common_foe      both sides stand menaced by the same third power
%%                   (hostility, war, or forces massed against them):
%%                   alignment against a shared threat, the classic
%%                   detente driver
%%   second_front    the mover is bleeding in an active war elsewhere:
%%                   two-front avoidance drives calm on this dyad
%%   embattled       a third party's war rages on the counterpart:
%%                   aid and ties toward a country under attack are
%%                   the patron's move (the on-record aggressor never
%%                   wears the victim's clause)
%%   trade_tie / treaty_tie / lifeline
%%                   the tie itself: a standing partnership, alliance,
%%                   or dependency is a reason to settle what strains
%%                   it (commercial peace, alliance management)
%%   standing_claim  the counterpart's documented demand stands on the
%%                   mover: pressure, even lodged before the telling
%%   aid_tie         aid already flows on the pair: donors conciliate
%%                   clients and clients their patrons
%%   occupation      an occupation stands on the pair: expensive to
%%                   the wearer of the boot, heavier on the worn
%%   allys_peace     cascading detente: the mover's ally or partner
%%                   has already, itself with reason, settled with
%%                   the counterpart
%%   reform          the counterpart has reformed: engagement rewards
%%                   it (reward-reform's reading, generalized)
%%   mutual_friend   structural balance under a hub: both sides tied
%%                   to the same MAJOR power (the accords pattern;
%%                   minor-tie transitivity licenses too much)
%%   encircled       three-plus standing foes: extreme isolation ends
%%                   in accommodation
%%   mutual_hurt / told_losses
%%                   ripeness proper: the two-sided hurting stalemate,
%%                   or the mover's economy fallen since the window
%%                   opened — settling after paying is priced
%%                   experience
%%   new_leadership  a told change of government on either side
%%                   resets what the old one froze
%%   reciprocity     GRIT proper: the counterpart's own driven hand,
%%                   held out earlier in the telling, answered in kind
%%   record_momentum this window's news already shows the channel
%%                   warming -- the pair's pooled reporting is
%%                   substantial (>= 40 events) and leans cooperative
%%                   (CAMEO roots 01-08, two-thirds or more): the
%%                   story continues a thaw the record has begun,
%%                   and can cite it
%%   strain          the mover is hurting at home -- a depressed
%%                   economy or an unquiet street: ripeness, the
%%                   embattled government that needs calm abroad
%%   thread          the pair was already on stage together in an
%%                   earlier beat that was ITSELF driven: a live
%%                   thread, not a new mystery -- and not a launder
%%                   (an undriven probe drives nothing downstream)
%%
%% Mediation answers a narrower question -- not "why would they talk"
%% but "why would THIS broker spend capital": a stake in either
%% disputant (playing for a relationship, or against some state
%% touching one), a standing tie to a side, a told crisis it steps
%% into, the war on its doorstep (adjacency), or its own economic
%% lifeline running through the conflict (dependency).
%% Statesmanship from nowhere pays like the rest.
%%
%% Ceasefire is deliberately exempt: war IS its driver (the doctrine
%% family's unripe_peace already prices peace between healthy
%% economies). Domestic conciliation (concede, ease-repression) is
%% the capitulation gate's business, not this file's.
%%
%% Budget: one undriven olive branch may be a probe -- like the one
%% unprovoked serious move coher allows as posturing -- two is a
%% pattern the story never earned. Families never trade off.

#const b_motive = 6.

%% ========================================================================
#program base.

#defined observed/4.

% the conciliatory register, by how the dyad projects: the settling
% and tie-building classes pay full freight, mere talk is cheaper
thawc("negotiate").         thawc("deescalate").
thawc("deescalate_relief"). thawc("lift_sanctions").
thawc("forge_ties").        thawc("provide_aid").
thawc("form_alliance").
talkc("consult"). talkc("summit").

% record momentum, from the window's raw pair counts (observed/4 --
% dumped for every grounding, unused by generate.lp): the pair's
% pooled reporting is substantial and leans cooperative. Roots 01-08
% are the CAMEO cooperation half; the volume floor keeps thin pairs
% from testifying (China-Israel's 22 reports say nothing), and the
% two-thirds lean separates a warming channel (China-Iran, 78% of
% 227) from an ordinary contested one (US-Iran, 49% of 7000)
coopRoot("01"). coopRoot("02"). coopRoot("03"). coopRoot("04").
coopRoot("05"). coopRoot("06"). coopRoot("07"). coopRoot("08").
obsCoop(A,B,N) :- country(A), country(B), A != B,
                  N = #sum{ K,R : observed(A,B,R,K), coopRoot(R) }.
obsTot(A,B,N)  :- country(A), country(B), A != B,
                  N = #sum{ K,R : observed(A,B,R,K) }.
momentum(A,B) :- obsCoop(A,B,C1), obsCoop(B,A,C2),
                 obsTot(A,B,T1),  obsTot(B,A,T2),
                 T1 + T2 >= 40, 3*(C1 + C2) >= 2*(T1 + T2).

#show drivenBy/2.

%% ========================================================================
#program step(t).

% the gated beats: a conciliatory dyad beat (dyad/4 already projects
% occ2/occ3 actor-first), and a mediation with its broker
thawBeat(S,T,t)     :- dyad(N,S,T,t), thawc(N).
thawBeat(S,T,t)     :- dyad(N,S,T,t), talkc(N).
brokerBeat(M,S,T,t) :- occ3("mediate",M,S,T,t).
brokerBeat(M,S,T,t) :- occ3("mediate_conflict",M,S,T,t).

% --- the drivers --------------------------------------------------------

% the dispute escalated on stage: a told coercive beat on the pair
% (the capitulation gate's pressed/3 is deliberately NOT reused here
% -- it counts standing hostility and sanctions, which for a thaw
% are the beat's own precondition, and a gate the precondition
% satisfies is no gate). The two directions carry the same license
% but their own names: the counterpart's pressure is ANSWERED, the
% mover's own campaign is WOUND DOWN -- the renderer must not say
% "answering the pressure" of a move the mover made itself
drv(S,T,told_pressure(T,S),t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                                 lvlf(N,L), L >= 2, TT < t.
drv(S,T,own_campaign(S,T),t)  :- thawBeat(S,T,t), dyad(N,S,T,TT),
                                 lvlf(N,L), L >= 2, TT < t.

% ...or the counterpart's material pressure stands on the MOVER --
% its sanctions, its forces massed: holding out costs. (The mover's
% OWN package and posture buy leverage, they explain nothing; and
% the ladder fluent itself is the thaw's precondition, not its why)
drv(S,T,under_sanctions(T,S),t) :- thawBeat(S,T,t),
                                   h2("sanctions",T,S,t-1).
drv(S,T,gunpoint(T,S),t)        :- thawBeat(S,T,t),
                                   h2("mobilized",T,S,t-1).

% the thaw serves a told stake: either side plays for the relationship
drv(S,T,stake(S,T),t) :- thawBeat(S,T,t), stakeWith(S,T).
drv(S,T,stake(T,S),t) :- thawBeat(S,T,t), stakeWith(T,S).

% alignment against a shared threat — hostility, war, forces massed
% against you, or an occupier's boot (form-alliance's own "both
% menaced by" reading)
foe(S,U,t) :- h2("hostile",S,U,t-1), country(S).
foe(S,U,t) :- h2("in_conflict",S,U,t-1), country(S).
foe(S,U,t) :- h2("mobilized",U,S,t-1), country(S).
foe(S,U,t) :- h2("occupies",U,S,t-1), country(S).
drv(S,T,common_foe(U),t) :- thawBeat(S,T,t), foe(S,U,t), foe(T,U,t),
                            U != S, U != T.

% ...and its positive mirror, structural balance: both sides in a
% GREAT POWER's orbit (standing tie to the same major power) settle
% under the hub's gravity — the accords pattern. Restricted to major
% hubs deliberately: friend-of-a-friend transitivity through minor
% ties licenses too much
drv(S,T,mutual_friend(U),t) :- thawBeat(S,T,t), tie2(S,U,t),
                               tie2(T,U,t), h1("major_power",U,t-1),
                               U != S, U != T.

% hemmed in on every side: three or more standing foes drive the
% search for any off-ramp (extreme isolation ends in accommodation)
drv(S,T,encircled(S),t) :- thawBeat(S,T,t),
                           3 <= #count{ U : foe(S,U,t) }.

% both hurting and neither winning: the two-sided hurting stalemate,
% ripeness proper (strain below is the mover's side alone)
drv(S,T,mutual_hurt(S,T),t) :- thawBeat(S,T,t), econ(S,X,t-1), X <= 3,
                               econ(T,Y,t-1), Y <= 3.

% the mover has paid on stage: its economy has fallen since the
% window opened — settling after told losses is priced experience
drv(S,T,told_losses(S),t) :- thawBeat(S,T,t), econ(S,X0,0),
                             econ(S,X1,t-1), X1 < X0.

% a new broom on either side: a told change of government resets
% relations the old one had frozen
drv(S,T,new_leadership(S),t) :- thawBeat(S,T,t),
                                occ2("government_falls",S,P,TT), TT < t.
drv(S,T,new_leadership(T),t) :- thawBeat(S,T,t),
                                occ2("government_falls",T,P,TT), TT < t.

% GRIT proper: the counterpart itself held out a driven hand earlier
% in the telling — reciprocation answers it in kind (thread covers
% the rest of the told fabric; this one earns its own name)
drv(S,T,reciprocity(T),t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                             thawc(N), TT < t, mDriven(TT).

% the mover is bleeding on another front: an active war elsewhere
% drives calm on this dyad (two-front avoidance)
drv(S,T,second_front(S,U),t) :- thawBeat(S,T,t),
                                h2("in_conflict",S,U,t-1), U != T.

% the counterpart is EMBATTLED: a third party's war rages on it —
% aid and ties toward a country under attack are the patron's move,
% and the war is the reason the reader expects to hear (not the
% technically-shared foe two theaters away). The initiated guard
% keeps the on-record aggressor from wearing the victim's clause;
% wars with no record carry no mark and stay two-sided, as elsewhere
drv(S,T,embattled(T,U),t) :- thawBeat(S,T,t),
                             h2("in_conflict",T,U,t-1), U != S,
                             not h2("initiated",T,U,t-1).

% the tie itself: standing trade or treaty bonds on the pair are a
% reason to settle what strains them (commercial peace; alliance
% management), and a dependency in either direction doubly so
drv(S,T,trade_tie(S,T),t)  :- thawBeat(S,T,t), h2("partners",S,T,t-1).
drv(S,T,treaty_tie(S,T),t) :- thawBeat(S,T,t), h2("allied",S,T,t-1).
drv(S,T,lifeline(S,T),t)   :- thawBeat(S,T,t), h2("dependent",S,T,t-1).
drv(S,T,lifeline(T,S),t)   :- thawBeat(S,T,t), h2("dependent",T,S,t-1).

% aid already flows on the pair: donors conciliate their clients and
% clients their patrons — the flow is a stake in calm
drv(S,T,aid_tie(S,T),t) :- thawBeat(S,T,t), h2("aid",S,T,t-1).
drv(S,T,aid_tie(T,S),t) :- thawBeat(S,T,t), h2("aid",T,S,t-1).

% an occupation on the pair: the boot is expensive to the wearer and
% heavier on the worn — either side settling is driven by its weight
drv(S,T,occupation(S,T),t) :- thawBeat(S,T,t), h2("occupies",S,T,t-1).
drv(S,T,occupation(T,S),t) :- thawBeat(S,T,t), h2("occupies",T,S,t-1).

% cascading detente: an ally or partner of the mover has already —
% and itself with reason — settled with the counterpart; following
% a friend to the table is follow-through, not mystery
tie2(S,U,t) :- h2("partners",S,U,t-1), country(S), country(U).
tie2(S,U,t) :- h2("allied",S,U,t-1), country(S), country(U).
drv(S,T,allys_peace(U),t) :- thawBeat(S,T,t), tie2(S,U,t), U != T,
                             dyad(N,U,T,TT), thawc(N), TT < t,
                             mDriven(TT).
drv(S,T,allys_peace(U),t) :- thawBeat(S,T,t), tie2(S,U,t), U != T,
                             dyad(N,T,U,TT), thawc(N), TT < t,
                             mDriven(TT).

% a standing claim on the mover: the documented demand is pressure
% even when its lodging predates the telling
drv(S,T,standing_claim(T,S),t) :- thawBeat(S,T,t),
                                  h2("demanded",T,S,t-1).

% engagement rewards reform: a counterpart that has reformed invites
% the thaw (reward-reform's reading, generalized to the register)
drv(S,T,reform(T),t) :- thawBeat(S,T,t), h1("reformed",T,t-1).

% the record already shows the channel warming
drv(S,T,record_momentum(S,T),t) :- thawBeat(S,T,t), momentum(S,T).

% the mover is hurting at home: ripeness
drv(S,T,strain(S),t) :- thawBeat(S,T,t), econ(S,X,t-1), X <= 1.
% ...an unquiet street, or one held down by force: a lid is not calm,
% and the regime holding it seeks quiet abroad
unquiet("discontent"). unquiet("protesting"). unquiet("uprising").
unquiet("repressed").
drv(S,T,strain(S),t) :- thawBeat(S,T,t), unquiet(U), h2(U,P,S,t-1).

% a live thread: the pair was on stage together earlier -- but only
% a DRIVEN thread carries; an undriven probe must not launder every
% beat downstream of it (one cheap consult would otherwise buy the
% whole arc). Motivation propagates along the chain: it enters the
% story once, through a real driver, and flows -- it does not appear
% by touching. (mDriven looks strictly backwards, so the recursion
% through negation is stratified by time)
drv(S,T,thread(S,T),t) :- thawBeat(S,T,t), touch(S,T,TT), TT < t,
                          mDriven(TT).

driven(S,T,t) :- drv(S,T,_,t).
drivenBy(t,R) :- drv(_,_,R,t).

% a beat this family did not price: escalation (the coher family's
% business), or conciliation with a driver
mDriven(t) :- acted(t), not mPriced(t).
mPriced(t) :- implaus(motive,R,t,W).

% --- the broker's reasons ----------------------------------------------

bdrv(M,broker_stake(M,X),t)  :- brokerBeat(M,S,T,t), stakeWith(M,X),
                                dispt(X,S,T).
bdrv(M,broker_stake(M,X),t)  :- brokerBeat(M,S,T,t), advStake(M,X),
                                dispt(X,S,T).
dispt(S,S,T) :- country(S), country(T), S != T.
dispt(T,S,T) :- country(S), country(T), S != T.
tiec("partners"). tiec("allied"). tiec("aid").
bdrv(M,broker_tie(M,X),t)    :- brokerBeat(M,S,T,t), tiec(F),
                                h2(F,M,X,t-1), dispt(X,S,T).
bdrv(M,broker_crisis(S,T),t) :- brokerBeat(M,S,T,t), touch(S,T,TT),
                                TT < t, mDriven(TT).
% ...the war on its doorstep (spillover), or its own lifeline
% running through the conflict
bdrv(M,broker_neighbor(M,X),t) :- brokerBeat(M,S,T,t),
                                  h2("adjacent",M,X,t-1), dispt(X,S,T).
bdrv(M,broker_lifeline(M,X),t) :- brokerBeat(M,S,T,t),
                                  h2("dependent",M,X,t-1), dispt(X,S,T).
bdriven(M,t) :- bdrv(M,_,t).
drivenBy(t,R) :- bdrv(_,R,t).

% --- the coercive register's reasons (shown, never gated) ---------------

% escalation answers to the coher family, not this one — but its WHY
% rides the same drivenBy ledger, so the renderer can speak both
% registers: a declared quarrel pressed, retaliation for standing
% pressure, a told provocation answered, or an embattled government
% pointing its street outward
escBeat(S,T,t) :- dyad(N,S,T,t), lvlf(N,L), L >= 2.
drivenBy(t,against_stake(S,T))   :- escBeat(S,T,t), advStake(S,T).
drivenBy(t,under_sanctions(T,S)) :- escBeat(S,T,t), h2("sanctions",T,S,t-1).
drivenBy(t,gunpoint(T,S))        :- escBeat(S,T,t), h2("mobilized",T,S,t-1).
drivenBy(t,told_pressure(T,S))   :- escBeat(S,T,t), dyad(N,T,S,TT),
                                    lvlf(N,L), L >= 2, TT < t.
drivenBy(t,diversion(S))         :- escBeat(S,T,t), unquiet(U),
                                    h2(U,P,S,t-1).
drivenBy(t,standing_claim(S,T))  :- escBeat(S,T,t), h2("demanded",S,T,t-1).
% ...resistance to an occupier, solidarity with an ally's fight, and
% resentment of the counterpart's patronage of one's enemy
drivenBy(t,occupied(T,S))        :- escBeat(S,T,t), h2("occupies",T,S,t-1).
drivenBy(t,ally_solidarity(U))   :- escBeat(S,T,t), tie2(S,U,t),
                                    foe(U,T,t), U != T.
drivenBy(t,arming_enemy(T,U))    :- escBeat(S,T,t), h2("aid",T,U,t-1),
                                    foe(S,U,t).
% the concession register speaks too: coher's capitulation gate
% remains the judge, but a told concession's pressure sources ride
% the ledger so the fold can say what folded it
concilBeat(S,T,t) :- occ2("concede_demand",S,T,t), country(S),
                     country(T).
concilBeat(S,T,t) :- occ3("yield_to_pressure",S,T,P,t), country(S),
                     country(T).
concilBeat(S,T,t) :- occ2("surrender",S,T,t), country(S), country(T).
drivenBy(t,told_pressure(T,S))   :- concilBeat(S,T,t), dyad(N,T,S,TT),
                                    lvlf(N,L), L >= 2, TT < t.
drivenBy(t,under_sanctions(T,S)) :- concilBeat(S,T,t),
                                    h2("sanctions",T,S,t-1).
drivenBy(t,gunpoint(T,S))        :- concilBeat(S,T,t),
                                    h2("mobilized",T,S,t-1).
drivenBy(t,standing_claim(T,S))  :- concilBeat(S,T,t),
                                    h2("demanded",T,S,t-1).

% ...and the patronage register: a third-party front funded names
% its reason -- the alliance or partnership served, the war raging
% on the client, the shared threat, the quarrel pressed by proxy.
% (Whether the funding CUTS AGAINST the funder's own book on the
% adversary is rational.lp's cross_purposes charge; here the beat
% only says why it happened -- these were the last bare sentences
% in the telling)
patronBeat(S,T,U,t) :- occ3("sustain_ally",S,T,U,t).
patronBeat(S,T,U,t) :- occ3("arm_ally",S,T,U,t).
patronBeat(S,T,U,t) :- occ3("back_ally",S,U,T,t).
patronBeat(S,T,U,t) :- occ4("join_war",S,U,T,P,t).
drivenBy(t,treaty_tie(S,T))    :- patronBeat(S,T,U,t), h2("allied",S,T,t-1).
drivenBy(t,trade_tie(S,T))     :- patronBeat(S,T,U,t), h2("partners",S,T,t-1).
drivenBy(t,aid_tie(S,T))       :- patronBeat(S,T,U,t), h2("aid",S,T,t-1).
drivenBy(t,common_foe(U))      :- patronBeat(S,T,U,t), foe(S,U,t).
drivenBy(t,against_stake(S,U)) :- patronBeat(S,T,U,t), advStake(S,U).
drivenBy(t,embattled(T,U))     :- patronBeat(S,T,U,t),
                                  h2("in_conflict",T,U,t-1),
                                  not h2("initiated",T,U,t-1).

% ...opportunism against a reeling counterpart, and answered betrayal
drivenBy(t,opportunism(S,T))     :- escBeat(S,T,t), econ(T,X,t-1),
                                    X <= 1.
drivenBy(t,betrayal(T))          :- escBeat(S,T,t),
                                    occ2("renounce_alliance",T,S,TT),
                                    TT < t.
drivenBy(t,betrayal(T))          :- escBeat(S,T,t),
                                    occ3("defect_to",T,S,U,TT), TT < t.

% --- the price ----------------------------------------------------------

implaus(motive, thaw_from_nowhere(N,S,T), t, 5) :-
    dyad(N,S,T,t), thawc(N), not driven(S,T,t).
implaus(motive, talks_from_nowhere(S,T), t, 3) :-
    dyad("consult",S,T,t), not driven(S,T,t).
implaus(motive, statesmanship_from_nowhere(M,S,T), t, 4) :-
    brokerBeat(M,S,T,t), not bdriven(M,t).

%% ========================================================================
#program check(t).

:- query(t), #sum{ W,R,TT : implaus(motive,R,TT,W) } > b_motive.
