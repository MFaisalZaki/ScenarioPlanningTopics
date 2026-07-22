%% motive.lp -- realism family: conciliation needs a reason.
%%
%% coher.lp guards escalation; this file is its cooperative mirror:
%% NO THAW FROM NOWHERE. Every conciliatory beat (negotiate,
%% deescalate, lift sanctions, forge ties, ...) must have a driver
%% the reader could point to, or it pays. Every driver found is
%% shown as drivenBy/2, so the renderer can SAY why a beat happened.
%% Drivers that cite a TOLD beat also record which one, as
%% chainEdge(TT,t) -- the chain ledger the depth objective
%% (protagonist.lp) climbs. And a pressure citation EXPIRES: once
%% the pair settles on stage (a conciliatory beat either direction,
%% or a ceasefire), pressure told before the settlement cannot be
%% cited after it -- "answering" a threat the pair already talked
%% down is re-litigation, not response, and the depth objective
%% must not farm the see-saw it would otherwise license. Standing
%% pressure expires the same way: sanctions in force and forces
%% massed as the pair settles are STEPPED OVER by the settlement
%% (liveMark) -- they reason no one here, in coher's pressed, or in
%% dynam's prelude until dropped and re-laid. Only dynam's
%% loaded_gun still reads the raw posture: the license dies, the
%% gun stays priced.
%%
%% A driver must be a fact BEYOND the beat's own precondition
%% ("they were hostile" answers "could they deescalate?", never
%% "why now?"). Any one of these suffices:
%%   told_pressure /   the dispute escalated on stage: the
%%   own_campaign      counterpart's pressure is answered, or the
%%                     mover's own campaign is wound down
%%   under_sanctions / the counterpart's material pressure stands on
%%   gunpoint          the mover (its sanctions, its massed forces)
%%   stake             either side plays for the relationship
%%   common_foe        both menaced by the same third power
%%   mutual_friend     both tied to the same major power (the
%%                     accords pattern)
%%   encircled         three-plus standing foes: isolation ends in
%%                     accommodation
%%   mutual_hurt       both economies depressed: hurting stalemate
%%   told_losses       the mover's economy fell during the story
%%   new_leadership    a government fell on either side
%%   reciprocity       the counterpart's own driven olive branch,
%%                     answered in kind
%%   second_front      the mover is at war elsewhere
%%   embattled         the counterpart is under attack by a third
%%                     party (aid toward a victim is a patron's move)
%%   trade_tie /       a standing partnership, alliance, or
%%   treaty_tie /      dependency is a reason to settle what
%%   lifeline          strains it
%%   aid_tie           aid already flows on the pair
%%   occupation        an occupation weighs on the pair
%%   allys_peace       the mover's ally already settled with the
%%                     counterpart, itself with reason
%%   standing_claim    the counterpart's documented demand stands
%%   reform            the counterpart has reformed
%%   record_momentum   the news record already shows the channel
%%                     warming (>= 40 reports, two-thirds
%%                     cooperative)
%%   brokered_channel  a broker has already mediated the pair on
%%                     stage: the reopened channel is why the talks
%%                     happen NOW
%%   strain            the mover is hurting at home: a depressed
%%                     economy or an unquiet street
%%   thread            the pair was already on stage in an earlier
%%                     beat that was ITSELF driven (an undriven
%%                     probe licenses nothing downstream)
%%
%% Mediation asks a narrower question -- why would THIS broker spend
%% capital: a stake in a disputant, a standing tie to one, a told
%% crisis it steps into, the war next door, or its own lifeline
%% through the conflict.
%%
%% Escalation and patronage beats are NOT gated here, but their
%% reasons ride the same drivenBy ledger so the renderer can speak
%% every register.
%%
%% Ceasefire is exempt: war IS its driver (doctrine's unripe_peace
%% prices peace between healthy economies). Budget: b_motive -- one
%% undriven olive branch may be a probe, two is a pattern.

#const b_motive = 6.

%% ========================================================================
#program base.

#defined observed/4.

% the conciliatory register, by how the dyad projects: the settling
% and tie-building classes pay full freight, mere talk is cheaper
thawClass("negotiate").         thawClass("deescalate").
thawClass("deescalate_relief"). thawClass("lift_sanctions").
thawClass("forge_ties").        thawClass("provide_aid").
thawClass("form_alliance").
talkClass("consult"). talkClass("summit").

% the settling classes CLOSE a quarrel: a conciliatory beat on the
% pair, or a ceasefire, answers every pressure told before it --
% mere talk (consult, summit) closes nothing
settlingClass(N) :- thawClass(N).
settlingClass("ceasefire").

% the marks a settlement can step over -- and their standing at the
% window's open, before any settlement could have stepped over them
pressureMark("mobilized"). pressureMark("sanctions").
liveMark(F,S,T,0) :- holds2(F,S,T,0), pressureMark(F).

% record momentum, from the window's raw pair counts (observed/4 --
% dumped for every grounding, unused by generate.lp): the pair's
% pooled reporting is substantial and leans cooperative. Roots 01-08
% are the CAMEO cooperation half; the volume floor keeps thin pairs
% from testifying (China-Israel's 22 reports say nothing), and the
% two-thirds lean separates a warming channel (China-Iran, 78% of
% 227) from an ordinary contested one (US-Iran, 49% of 7000)
coopRoot("01"). coopRoot("02"). coopRoot("03"). coopRoot("04").
coopRoot("05"). coopRoot("06"). coopRoot("07"). coopRoot("08").
observedCoop(A,B,N) :- country(A), country(B), A != B,
                  N = #sum{ K,R : observed(A,B,R,K), coopRoot(R) }.
observedTotal(A,B,N)  :- country(A), country(B), A != B,
                  N = #sum{ K,R : observed(A,B,R,K) }.
momentum(A,B) :- observedCoop(A,B,C1), observedCoop(B,A,C2),
                 observedTotal(A,B,T1),  observedTotal(B,A,T2),
                 T1 + T2 >= 40, 3*(C1 + C2) >= 2*(T1 + T2).

#show drivenBy/2.

%% ========================================================================
#program step(t).

% the gated beats: a conciliatory dyad beat (dyad/4 already projects
% event2/event3 actor-first), and a mediation with its broker
thawBeat(S,T,t)     :- dyad(N,S,T,t), thawClass(N).
thawBeat(S,T,t)     :- dyad(N,S,T,t), talkClass(N).
brokerBeat(M,S,T,t) :- event3("mediate",M,S,T,t).
brokerBeat(M,S,T,t) :- event3("mediate_conflict",M,S,T,t).

% --- the drivers --------------------------------------------------------

% the pair made peace on stage at t, in either direction
pairCalm(S,T,t) :- dyad(N,S,T,t), settlingClass(N).
pairCalm(S,T,t) :- dyad(N,T,S,t), settlingClass(N).

% a pressure told at TT whose pair has SINCE settled is closed as of
% t: no driver may cite it -- the settlement answered it (the
% settling beat itself may still cite it: TT < TS < t is strict on
% both sides)
quarrelClosed(A,B,TT,t) :- escBeat(A,B,TT), pairCalm(A,B,TS),
                           TT < TS, TS < t.

% ...and standing pressure expires the same way: a mark that stood
% through the settling beat and has stood untouched since is STEPPED
% OVER -- the settlement was made under it, so it reasons no one.
% This was the see-saw's residual fuel (state never expired while it
% stood: one settlement bought gunpoint licenses forever). Dropped
% and re-laid after the settlement is a NEW gun, live again; and the
% posture itself stays priced -- dynam's loaded_gun deliberately
% reads the raw state, pulling toward the demobilize beat that
% clears it
steppedOver(F,S,T,t) :- pairCalm(S,T,t), holds2(F,S,T,t), pressureMark(F).
steppedOver(F,S,T,t) :- steppedOver(F,S,T,t-1), holds2(F,S,T,t).
liveMark(F,S,T,t)    :- holds2(F,S,T,t), pressureMark(F),
                        not steppedOver(F,S,T,t).

% the dispute escalated on stage: a told coercive beat on the pair
% (the capitulation gate's pressed/3 is deliberately NOT reused here
% -- it counts standing hostility and sanctions, which for a thaw
% are the beat's own precondition, and a gate the precondition
% satisfies is no gate). The two directions carry the same license
% but their own names: the counterpart's pressure is ANSWERED, the
% mover's own campaign is WOUND DOWN -- the renderer must not say
% "answering the pressure" of a move the mover made itself
thawDriver(S,T,told_pressure(T,S),t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(T,S,TT,t).
thawDriver(S,T,own_campaign(S,T),t)  :- thawBeat(S,T,t), dyad(N,S,T,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(S,T,TT,t).
% ...and the CHAIN LEDGER, kept beside each temporal driver: every
% driver that cites a told beat also records WHICH beat, as
% chainEdge(TT,t) -- the depth objective (protagonist.lp) climbs
% these edges. State-read drivers (sanctions standing, an economy
% down) leave no edge: they cite the world, not a beat
chainEdge(TT,t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(T,S,TT,t).
chainEdge(TT,t) :- thawBeat(S,T,t), dyad(N,S,T,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(S,T,TT,t).

% ...or the counterpart's material pressure stands LIVE on the
% MOVER -- its sanctions, its forces massed, not yet stepped over
% by a settlement: holding out costs. (The mover's OWN package and
% posture buy leverage, they explain nothing; and the ladder fluent
% itself is the thaw's precondition, not its why)
thawDriver(S,T,under_sanctions(T,S),t) :- thawBeat(S,T,t),
                                   liveMark("sanctions",T,S,t-1).
thawDriver(S,T,gunpoint(T,S),t)        :- thawBeat(S,T,t),
                                   liveMark("mobilized",T,S,t-1).

% the thaw serves a told stake: either side plays for the relationship
thawDriver(S,T,stake(S,T),t) :- thawBeat(S,T,t), affiliativeStake(S,T).
thawDriver(S,T,stake(T,S),t) :- thawBeat(S,T,t), affiliativeStake(T,S).

% alignment against a shared threat — hostility, war, forces massed
% against you, or an occupier's boot (form-alliance's own "both
% menaced by" reading)
foe(S,U,t) :- holds2("hostile",S,U,t-1), country(S).
foe(S,U,t) :- holds2("in_conflict",S,U,t-1), country(S).
foe(S,U,t) :- holds2("mobilized",U,S,t-1), country(S).
foe(S,U,t) :- holds2("occupies",U,S,t-1), country(S).
thawDriver(S,T,common_foe(U),t) :- thawBeat(S,T,t), foe(S,U,t), foe(T,U,t),
                            U != S, U != T.

% ...and its positive mirror, structural balance: both sides in a
% GREAT POWER's orbit (standing tie to the same major power) settle
% under the hub's gravity — the accords pattern. Restricted to major
% hubs deliberately: friend-of-a-friend transitivity through minor
% ties licenses too much
thawDriver(S,T,mutual_friend(U),t) :- thawBeat(S,T,t), friendlyTie(S,U,t),
                               friendlyTie(T,U,t), holds1("major_power",U,t-1),
                               U != S, U != T.

% hemmed in on every side: three or more standing foes drive the
% search for any off-ramp (extreme isolation ends in accommodation)
thawDriver(S,T,encircled(S),t) :- thawBeat(S,T,t),
                           3 <= #count{ U : foe(S,U,t) }.

% both hurting and neither winning: the two-sided hurting stalemate,
% ripeness proper (strain below is the mover's side alone)
thawDriver(S,T,mutual_hurt(S,T),t) :- thawBeat(S,T,t), economy(S,X,t-1), X <= 3,
                               economy(T,Y,t-1), Y <= 3.

% the mover has paid on stage: its economy has fallen since the
% window opened — settling after told losses is priced experience
thawDriver(S,T,told_losses(S),t) :- thawBeat(S,T,t), economy(S,X0,0),
                             economy(S,X1,t-1), X1 < X0.

% a new broom on either side: a told change of government resets
% relations the old one had frozen
thawDriver(S,T,new_leadership(S),t) :- thawBeat(S,T,t),
                                event2("government_falls",S,P,TT), TT < t.
thawDriver(S,T,new_leadership(T),t) :- thawBeat(S,T,t),
                                event2("government_falls",T,P,TT), TT < t.
chainEdge(TT,t) :- thawBeat(S,T,t), event2("government_falls",S,_,TT),
                                TT < t.
chainEdge(TT,t) :- thawBeat(S,T,t), event2("government_falls",T,_,TT),
                                TT < t.

% GRIT proper: the counterpart itself held out a driven hand earlier
% in the telling — reciprocation answers it in kind (thread covers
% the rest of the told fabric; this one earns its own name)
thawDriver(S,T,reciprocity(T),t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                             thawClass(N), TT < t, motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                             thawClass(N), TT < t, motiveDriven(TT).

% the mover is bleeding on another front: an active war elsewhere
% drives calm on this dyad (two-front avoidance)
thawDriver(S,T,second_front(S,U),t) :- thawBeat(S,T,t),
                                holds2("in_conflict",S,U,t-1), U != T.

% the counterpart is EMBATTLED: a third party's war rages on it —
% aid and ties toward a country under attack are the patron's move,
% and the war is the reason the reader expects to hear (not the
% technically-shared foe two theaters away). The initiated guard
% keeps the on-record aggressor from wearing the victim's clause;
% wars with no record carry no mark and stay two-sided, as elsewhere
thawDriver(S,T,embattled(T,U),t) :- thawBeat(S,T,t),
                             holds2("in_conflict",T,U,t-1), U != S,
                             not holds2("initiated",T,U,t-1).

% the tie itself: standing trade or treaty bonds on the pair are a
% reason to settle what strains them (commercial peace; alliance
% management), and a dependency in either direction doubly so
thawDriver(S,T,trade_tie(S,T),t)  :- thawBeat(S,T,t), holds2("partners",S,T,t-1).
thawDriver(S,T,treaty_tie(S,T),t) :- thawBeat(S,T,t), holds2("allied",S,T,t-1).
thawDriver(S,T,lifeline(S,T),t)   :- thawBeat(S,T,t), holds2("dependent",S,T,t-1).
thawDriver(S,T,lifeline(T,S),t)   :- thawBeat(S,T,t), holds2("dependent",T,S,t-1).

% aid already flows on the pair: donors conciliate their clients and
% clients their patrons — the flow is a stake in calm
thawDriver(S,T,aid_tie(S,T),t) :- thawBeat(S,T,t), holds2("aid",S,T,t-1).
thawDriver(S,T,aid_tie(T,S),t) :- thawBeat(S,T,t), holds2("aid",T,S,t-1).

% an occupation on the pair: the boot is expensive to the wearer and
% heavier on the worn — either side settling is driven by its weight
thawDriver(S,T,occupation(S,T),t) :- thawBeat(S,T,t), holds2("occupies",S,T,t-1).
thawDriver(S,T,occupation(T,S),t) :- thawBeat(S,T,t), holds2("occupies",T,S,t-1).

% cascading detente: an ally or partner of the mover has already —
% and itself with reason — settled with the counterpart; following
% a friend to the table is follow-through, not mystery
friendlyTie(S,U,t) :- holds2("partners",S,U,t-1), country(S), country(U).
friendlyTie(S,U,t) :- holds2("allied",S,U,t-1), country(S), country(U).
thawDriver(S,T,allys_peace(U),t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,U,T,TT), thawClass(N), TT < t,
                             motiveDriven(TT).
thawDriver(S,T,allys_peace(U),t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,T,U,TT), thawClass(N), TT < t,
                             motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,U,T,TT), thawClass(N), TT < t,
                             motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,T,U,TT), thawClass(N), TT < t,
                             motiveDriven(TT).

% a standing claim on the mover: the documented demand is pressure
% even when its lodging predates the telling
thawDriver(S,T,standing_claim(T,S),t) :- thawBeat(S,T,t),
                                  holds2("demanded",T,S,t-1).

% engagement rewards reform: a counterpart that has reformed invites
% the thaw (reward-reform's reading, generalized to the register)
thawDriver(S,T,reform(T),t) :- thawBeat(S,T,t), holds1("reformed",T,t-1).

% the record already shows the channel warming
thawDriver(S,T,record_momentum(S,T),t) :- thawBeat(S,T,t), momentum(S,T).

% a broker already reopened the pair's channel on stage: the
% mediation is why the talks happen NOW (a brokerBeat leaves no
% interacted mark on the mediated pair, so without this the broker's
% work licensed nothing downstream — the one gap the telling kept
% tripping on)
thawDriver(S,T,brokered_channel(M),t) :- thawBeat(S,T,t),
                                  brokerBeat(M,S,T,TT), TT < t.
thawDriver(S,T,brokered_channel(M),t) :- thawBeat(S,T,t),
                                  brokerBeat(M,T,S,TT), TT < t.
chainEdge(TT,t) :- thawBeat(S,T,t), brokerBeat(_,S,T,TT), TT < t.
chainEdge(TT,t) :- thawBeat(S,T,t), brokerBeat(_,T,S,TT), TT < t.

% the mover is hurting at home: ripeness
thawDriver(S,T,strain(S),t) :- thawBeat(S,T,t), economy(S,X,t-1), X <= 1.
% ...an unquiet street, or one held down by force: a lid is not calm,
% and the regime holding it seeks quiet abroad
unquiet("discontent"). unquiet("protesting"). unquiet("uprising").
unquiet("repressed").
thawDriver(S,T,strain(S),t) :- thawBeat(S,T,t), unquiet(U), holds2(U,P,S,t-1).

% a live thread: the pair was on stage together earlier -- but only
% a DRIVEN thread carries; an undriven probe must not launder every
% beat downstream of it (one cheap consult would otherwise buy the
% whole arc). Motivation propagates along the chain: it enters the
% story once, through a real driver, and flows -- it does not appear
% by touching. (motiveDriven looks strictly backwards, so the recursion
% through negation is stratified by time)
thawDriver(S,T,thread(S,T),t) :- thawBeat(S,T,t), interacted(S,T,TT), TT < t,
                          motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), interacted(S,T,TT), TT < t,
                          motiveDriven(TT).

driven(S,T,t) :- thawDriver(S,T,_,t).
drivenBy(t,R) :- thawDriver(_,_,R,t).

% a beat this family did not price: escalation (the coher family's
% business), or conciliation with a driver
motiveDriven(t) :- acted(t), not motivePriced(t).
motivePriced(t) :- implausibility(motive,R,t,W).

% --- the broker's reasons ----------------------------------------------

brokerDriver(M,broker_stake(M,X),t)  :- brokerBeat(M,S,T,t), affiliativeStake(M,X),
                                disputantOf(X,S,T).
brokerDriver(M,broker_stake(M,X),t)  :- brokerBeat(M,S,T,t), adversarialStake(M,X),
                                disputantOf(X,S,T).
disputantOf(S,S,T) :- country(S), country(T), S != T.
disputantOf(T,S,T) :- country(S), country(T), S != T.
tieClass("partners"). tieClass("allied"). tieClass("aid").
brokerDriver(M,broker_tie(M,X),t)    :- brokerBeat(M,S,T,t), tieClass(F),
                                holds2(F,M,X,t-1), disputantOf(X,S,T).
brokerDriver(M,broker_crisis(S,T),t) :- brokerBeat(M,S,T,t), interacted(S,T,TT),
                                TT < t, motiveDriven(TT).
chainEdge(TT,t) :- brokerBeat(_,S,T,t), interacted(S,T,TT), TT < t,
                                motiveDriven(TT).
% ...the war on its doorstep (spillover), or its own lifeline
% running through the conflict
brokerDriver(M,broker_neighbor(M,X),t) :- brokerBeat(M,S,T,t),
                                  holds2("adjacent",M,X,t-1), disputantOf(X,S,T).
brokerDriver(M,broker_lifeline(M,X),t) :- brokerBeat(M,S,T,t),
                                  holds2("dependent",M,X,t-1), disputantOf(X,S,T).
brokerDriven(M,t) :- brokerDriver(M,_,t).
drivenBy(t,R) :- brokerDriver(_,R,t).

% --- the coercive register's reasons (shown, never gated) ---------------

% escalation answers to the coher family, not this one — but its WHY
% rides the same drivenBy ledger, so the renderer can speak both
% registers: a declared quarrel pressed, retaliation for standing
% pressure, a told provocation answered, or an embattled government
% pointing its street outward
escBeat(S,T,t) :- dyad(N,S,T,t), escalationLevel(N,L), L >= 2.
drivenBy(t,against_stake(S,T))   :- escBeat(S,T,t), adversarialStake(S,T).
drivenBy(t,under_sanctions(T,S)) :- escBeat(S,T,t), liveMark("sanctions",T,S,t-1).
drivenBy(t,gunpoint(T,S))        :- escBeat(S,T,t), liveMark("mobilized",T,S,t-1).
drivenBy(t,told_pressure(T,S))   :- escBeat(S,T,t), dyad(N,T,S,TT),
                                    escalationLevel(N,L), L >= 2, TT < t,
                                    not quarrelClosed(T,S,TT,t).
chainEdge(TT,t)                  :- escBeat(S,T,t), dyad(N,T,S,TT),
                                    escalationLevel(N,L), L >= 2, TT < t,
                                    not quarrelClosed(T,S,TT,t).
drivenBy(t,diversion(S))         :- escBeat(S,T,t), unquiet(U),
                                    holds2(U,P,S,t-1).
drivenBy(t,standing_claim(S,T))  :- escBeat(S,T,t), holds2("demanded",S,T,t-1).
% ...resistance to an occupier, solidarity with an ally's fight, and
% resentment of the counterpart's patronage of one's enemy
drivenBy(t,occupied(T,S))        :- escBeat(S,T,t), holds2("occupies",T,S,t-1).
drivenBy(t,ally_solidarity(U))   :- escBeat(S,T,t), friendlyTie(S,U,t),
                                    foe(U,T,t), U != T.
drivenBy(t,arming_enemy(T,U))    :- escBeat(S,T,t), holds2("aid",T,U,t-1),
                                    foe(S,U,t).
% the concession register speaks too: coher's capitulation gate
% remains the judge, but a told concession's pressure sources ride
% the ledger so the fold can say what folded it
concilBeat(S,T,t) :- event2("concede_demand",S,T,t), country(S),
                     country(T).
concilBeat(S,T,t) :- event3("yield_to_pressure",S,T,P,t), country(S),
                     country(T).
concilBeat(S,T,t) :- event2("surrender",S,T,t), country(S), country(T).
drivenBy(t,told_pressure(T,S))   :- concilBeat(S,T,t), dyad(N,T,S,TT),
                                    escalationLevel(N,L), L >= 2, TT < t,
                                    not quarrelClosed(T,S,TT,t).
chainEdge(TT,t)                  :- concilBeat(S,T,t), dyad(N,T,S,TT),
                                    escalationLevel(N,L), L >= 2, TT < t,
                                    not quarrelClosed(T,S,TT,t).
drivenBy(t,under_sanctions(T,S)) :- concilBeat(S,T,t),
                                    liveMark("sanctions",T,S,t-1).
drivenBy(t,gunpoint(T,S))        :- concilBeat(S,T,t),
                                    liveMark("mobilized",T,S,t-1).
drivenBy(t,standing_claim(T,S))  :- concilBeat(S,T,t),
                                    holds2("demanded",T,S,t-1).

% ...and the patronage register: a third-party front funded names
% its reason -- the alliance or partnership served, the war raging
% on the client, the shared threat, the quarrel pressed by proxy.
% (Whether the funding CUTS AGAINST the funder's own book on the
% adversary is rational.lp's cross_purposes charge; here the beat
% only says why it happened -- these were the last bare sentences
% in the telling)
patronBeat(S,T,U,t) :- event3("sustain_ally",S,T,U,t).
patronBeat(S,T,U,t) :- event3("arm_ally",S,T,U,t).
patronBeat(S,T,U,t) :- event3("back_ally",S,U,T,t).
patronBeat(S,T,U,t) :- event4("join_war",S,U,T,P,t).
drivenBy(t,treaty_tie(S,T))    :- patronBeat(S,T,U,t), holds2("allied",S,T,t-1).
drivenBy(t,trade_tie(S,T))     :- patronBeat(S,T,U,t), holds2("partners",S,T,t-1).
drivenBy(t,aid_tie(S,T))       :- patronBeat(S,T,U,t), holds2("aid",S,T,t-1).
drivenBy(t,common_foe(U))      :- patronBeat(S,T,U,t), foe(S,U,t).
drivenBy(t,against_stake(S,U)) :- patronBeat(S,T,U,t), adversarialStake(S,U).
drivenBy(t,embattled(T,U))     :- patronBeat(S,T,U,t),
                                  holds2("in_conflict",T,U,t-1),
                                  not holds2("initiated",T,U,t-1).

% ...opportunism against a reeling counterpart, and answered betrayal
drivenBy(t,opportunism(S,T))     :- escBeat(S,T,t), economy(T,X,t-1),
                                    X <= 1.
drivenBy(t,betrayal(T))          :- escBeat(S,T,t),
                                    event2("renounce_alliance",T,S,TT),
                                    TT < t.
drivenBy(t,betrayal(T))          :- escBeat(S,T,t),
                                    event3("defect_to",T,S,U,TT), TT < t.
chainEdge(TT,t)                  :- escBeat(S,T,t),
                                    event2("renounce_alliance",T,S,TT),
                                    TT < t.
chainEdge(TT,t)                  :- escBeat(S,T,t),
                                    event3("defect_to",T,S,_,TT), TT < t.

% --- the price ----------------------------------------------------------

implausibility(motive, thaw_from_nowhere(N,S,T), t, 5) :-
    dyad(N,S,T,t), thawClass(N), not driven(S,T,t).
implausibility(motive, talks_from_nowhere(S,T), t, 3) :-
    dyad("consult",S,T,t), not driven(S,T,t).
implausibility(motive, statesmanship_from_nowhere(M,S,T), t, 4) :-
    brokerBeat(M,S,T,t), not brokerDriven(M,t).

%% ========================================================================
#program check(t).

:- query(t), #sum{ W,R,TT : implausibility(motive,R,TT,W) } > b_motive.
