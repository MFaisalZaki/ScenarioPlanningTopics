%% geopolitics.lp -- the geopolitics topic: implements interface.lp for
%% the CAMEO conflict domain, and carries the irreducibly topical rules
%% the engine cannot own.
%%
%% Everything the engine (the polyscene encodings/) knows about this
%% world it reads through interface.lp; this file supplies those
%% predicates and then keeps:
%%   * the content HALVES of the shape families whose STRUCTURE the
%%     engine hoisted: coher's capitulation/groundless_campaign/
%%     moot_demand/prop_mediation, dynam's flip_flop/truce_broken/
%%     blitz_peace/dangling/loaded_gun, rational's actor-consistency
%%     charges, and the whole conciliation driver menu
%%   * the IR-doctrine family entire -- Zartman ripeness, Fearon
%%     audience costs, Leeds alliance reliability, George coercive
%%     diplomacy: named theories with no domain-independent analog,
%%     so no false generality is attempted
%%   * the record-gated role elections and the supporting cast
%%   * the abduction MENU and its rebuttals (the mechanism is engine's)
%%   * the budget POOLS: the engine sums implausibility per pool, this
%%     file declares which family lands in which pool and the caps
%%   * eight diversity AXES of its own (features.lp carries the seven
%%     generic ones and the behaviour contract): five tonal, three
%%     analyst-facing. Pure read-out, like the engine's
%%
%% Swap this file to retarget the engine; the polyscene encodings
%% (interface.lp among them) never change.

%% the domain's budgets (the engine caps each pool at these; families
%% never trade off across pools). Loosen a register with -c b_freq=30.
#const b_coher    = 6.
#const b_dynam    = 8.
#const b_rational = 6.
#const b_freq     = 6.   % scales: the freq pool cap is b_freq + 2 per beat
#const b_motive   = 6.
#const b_doctrine = 8.

% driver facts (present in a GDELT-grounded task; absent in a bare
% standalone run, where every rule reading them just goes quiet)
#defined escalationLevel/2.   % the LADDER_LEVEL table
#defined observed/4.          % pair/root reporting volumes
#defined observable/3.        % class -> CAMEO root + how the feed scores it
#defined rootRate/2.          % per-root rarity weight
#defined severity/2.          % within-root severity offsets
#defined driftRate/2.         % the record's net ladder churn
#defined motive/3.            % directed end-state stakes
#defined focalCountry/1.      % a named protagonist (task.extra_facts;
#defined antagonistCountry/1. % named opposition    absent, the record-
#defined allyCountry/1.       % named supporters    gated elections rule)

%% ========================================================================
#program base.

%% ---- principals & the core interface fills -----------------------------
% the story's principals (the compiled task also holds non-principal
% objects -- population groups -- that no pair template may range over)
country(C) :- has(C, type("country")).
agent(C)   :- country(C).

% the signed intensity ladder: the escalation classes are the positive
% (coercive) rungs, straight from the driver's LADDER_LEVEL table; the
% conciliatory classes are sign-neg. Unlisted classes are neutral
% background and get neither fact.
actionIntensity(N,L) :- escalationLevel(N,L).
actionSign(N,pos)    :- escalationLevel(N,L), L >= 1.
actionSign(N,neg)    :- thawClass(N).
actionSign(N,neg)    :- talkClass(N).

% capacity := the economy fluent (numeric level per country)
economy(C,X,0)  :- numval(variable(("economy",C)), X, 0).
capacity(C,X,0) :- economy(C,X,0).

% each country's economy is ITS OWN resource -- so the causal chain does
% not let a country self-ground a beat by spending then re-reading its
% economy (the impose_sanctions/arm_ally leverage gate, recover's ceiling)
resourceOf(variable(("economy",C)), C) :- country(C).

% tie := any standing relation on the pair, either direction. The
% engine only ever asks "are these two strangers?" (bolt); WHICH
% relations count is this list.
tieRel("hostile").   tieRel("tense").      tieRel("in_conflict"). tieRel("sanctions").
tieRel("talks").     tieRel("partners").   tieRel("allied").      tieRel("mobilized").
tieRel("dependent"). tieRel("adjacent").   tieRel("aid").         tieRel("occupies").
tie(S,T,0) :- holds2(F,S,T,0), tieRel(F).
tie(S,T,0) :- holds2(F,T,S,0), tieRel(F).

% stanceAt := the pair's rung on the RANKED relation ladder, as a
% number (higher = more conflictual). Powers the shape-of-change
% family (bad_faith, see_saw, drift_glut) in the engine.
ladderRank("neutral",0). ladderRank("tense",1).
ladderRank("hostile",2). ladderRank("in_conflict",3).
stanceAt(S,T,R,0) :- holds2(L,S,T,0), ladderRank(L,R).

% pressureStanding := A's standing coercive posture on B: massed
% forces or sanctions in force (only while LIVE -- a posture the
% pair's own settlement stepped over exempts nothing), or open
% hostilities (read raw). The ladder_jump template accepts it as
% prelude.
pressureStanding(S,T,0) :- liveMark("mobilized",S,T,0).
pressureStanding(S,T,0) :- liveMark("sanctions",S,T,0).
pressureStanding(S,T,0) :- holds2("in_conflict",S,T,0).

% schemas whose first two arguments are not an (actor, target) country
% pair -- exempt from the directed projection
dyadExempt("mediate"). dyadExempt("mediate_conflict"). dyadExempt("divert").

%% ---- the window's directed stakes (motive/3 driver facts) --------------
% affiliative stakes: a positive motive on a tie fluent reads "S wants
% good relations with T" -- coercing T attacks the relationship S plays
% for
tieFluent("partners"). tieFluent("allied").
affiliativeStake(S,T) :- motive(S, variable((F, S, T)), W), tieFluent(F), W > 0.
affiliativeStake(S,T) :- motive(S, variable((F, T, S)), W), tieFluent(F), W > 0.
% adversarial stakes: a reason S might coerce T
adversarialStake(S,T) :- motive(S, variable((_, T, _)), W), W < 0, country(T).
adversarialStake(S,T) :- motive(S, variable((_, _, T)), W), W < 0, country(T).
adversarialStake(S,T) :- motive(S, variable((F, S, T)), W), W > 0, not tieFluent(F).
adversarialStake(S,T) :- motive(S, variable((_, T)), W), W > 0, country(T).

%% ---- record momentum (motive family + role elections read it) ----------
% the pair's pooled reporting is substantial and leans cooperative.
% Roots 01-08 are the CAMEO cooperation half; the volume floor keeps
% thin pairs from testifying, the two-thirds lean separates a warming
% channel from an ordinary contested one
coopRoot("01"). coopRoot("02"). coopRoot("03"). coopRoot("04").
coopRoot("05"). coopRoot("06"). coopRoot("07"). coopRoot("08").
observedCoop(A,B,N) :- country(A), country(B), A != B,
                  N = #sum{ K,R : observed(A,B,R,K), coopRoot(R) }.
observedTotal(A,B,N)  :- country(A), country(B), A != B,
                  N = #sum{ K,R : observed(A,B,R,K) }.
momentum(A,B) :- observedCoop(A,B,C1), observedCoop(B,A,C2),
                 observedTotal(A,B,T1),  observedTotal(B,A,T2),
                 T1 + T2 >= 40, 3*(C1 + C2) >= 2*(T1 + T2).

%% ---- the conciliatory register (motive family) -------------------------
% the settling and tie-building classes pay full freight, mere talk is
% cheaper; the settling classes CLOSE a quarrel
thawClass("negotiate").         thawClass("deescalate").
thawClass("deescalate_relief"). thawClass("lift_sanctions").
thawClass("forge_ties").        thawClass("provide_aid").
thawClass("form_alliance").     thawClass("answer_appeal").
talkClass("consult"). talkClass("summit").
settlingClass(N) :- thawClass(N).
settlingClass("ceasefire").

% the marks a settlement can step over, and their standing at the open
pressureMark("mobilized"). pressureMark("sanctions").
liveMark(F,S,T,0) :- holds2(F,S,T,0), pressureMark(F).

% the concession classes (coher family)
concessionClass("concede_demand"). concessionClass("yield_to_pressure").
concessionClass("concede_under_duress").

%% ---- template fills the engine's generic families read ------------------
% conciliation gate: which sign-neg classes are priced, and at what
% weight -- full freight for the settling/tie-building classes, cheaper
% for talk. summit carries no gateWeight, so it is tracked but never
% priced (an unpriced probe), exactly as before.
gateWeight("negotiate",5).        gateWeight("deescalate",5).
gateWeight("deescalate_relief",5). gateWeight("lift_sanctions",5).
gateWeight("forge_ties",5).       gateWeight("provide_aid",5).
gateWeight("form_alliance",5).    gateWeight("answer_appeal",5).
gateWeight("consult",3).

% dramaturgy exemptions: genuinely repeatable classes (stutter/retold),
% the direction-blind symmetric classes (retold), and the broker pair
sustainedClass("recover"). sustainedClass("sustain_ally"). sustainedClass("offensive").
symmetricClass("negotiate"). symmetricClass("consult"). symmetricClass("summit").
symmetricClass("ceasefire"). symmetricClass("forge_ties"). symmetricClass("form_alliance").
brokerSymClass("mediate"). brokerSymClass("mediate_conflict").

% hidden classes: a covert operation is seen only by its initiator
% (the v4 perception layer runs the fog-of-war ledger over it; on
% engines without that layer the declaration is inert)
covertClass("covert_op").

% base-rate rarity (novelty family): the record's per-root weight,
% joined per class through the news-feed table, plus the within-root
% severity offset. Unlisted classes pay the engine's default.
rarity(N, W+D) :- observable(N, R, _), rootRate(R, W), severity(N, D).
rarity(N, W)   :- observable(N, R, _), rootRate(R, W), not severity(N, _).

% the SAME price, read off the pair's own record instead of the
% archive's (rootRateOn/4, priced by the grounder against what the
% board's split predicts for a dyad of that size). The engine prefers
% it for any beat whose leading arguments are the acting pair, so a
% strike between two powers who trade fire every week is charged as the
% routine it is, while the same strike between two who never have stays
% expensive.
%
% OFF by default (dyad_rarity=0): rarityOn/4 is then empty and every
% beat pays the archive-wide rarity/2, which is the pricing every
% result before this switch was generated under. Turn it on with
% -c dyad_rarity=1.
% dyadExempt classes are skipped: their first two arguments are not an
% (actor, target) pair, so the pair the engine would join on is not the
% pair the record would price.
#const dyad_rarity = 0.
rarityOn(N, A, B, W+D) :- dyad_rarity = 1, observable(N, R, _),
                          not dyadExempt(N),
                          rootRateOn(R, A, B, W), severity(N, D).
rarityOn(N, A, B, W)   :- dyad_rarity = 1, observable(N, R, _),
                          not dyadExempt(N),
                          rootRateOn(R, A, B, W), not severity(N, _).

%% ---- the abduction menu (the mechanism is the engine's) ----------------
% the analyst may posit ONE unobservable premise; the engine owns the
% at-most-one choice, the necessity minimize and the coverage floor.
% This file owns the MENU and its teeth.
candidatePremise(quiet_understanding(S,T)) :- country(S), country(T), S < T.
candidatePremise(domestic_turn(S))         :- country(S).
candidatePremise(hidden_grievance(S,T))    :- country(S), country(T), S != T.
candidatePremise(domestic_hardening(S))    :- country(S).

% the escalation premises' teeth: the assumed stake waives coher's
% groundless_campaign on the licensed direction (read below)
premiseCampaign(S,T) :- posit(hidden_grievance(S,T)).
premiseCampaign(S,T) :- posit(domestic_hardening(S)), country(T), S != T.

%% ---- the budget pools ---------------------------------------------------
% each family -> its pool; the engine sums implausibility per pool and
% caps it. The engine's hoisted families join the domain family they
% were split from, so every charge counts against exactly the cap it
% did before.
inPool(coher, p_coher).   inPool(contact, p_coher).   inPool(continuity, p_coher).
inPool(dynam, p_dynam).   inPool(pacing, p_dynam).    inPool(repetition, p_dynam).
inPool(rational, p_rational). inPool(selfinterest, p_rational).
inPool(novelty, p_freq).
inPool(motivation, p_motive).
inPool(doctrine, p_doctrine).

%% ---- roles: the protagonist (record-gated election) --------------------
protagonist(C) :- focalCountry(C).
% newsWeight(C,N) :- country(C),
%     N = #sum{ K,B,R,out : observed(C,B,R,K) ;
%               K,B,R,in  : observed(B,C,R,K) }.
% topNewsWeight(M) :- M = #max{ N : newsWeight(_,N) }.
% focalNominee(C) :- newsWeight(C,N), topNewsWeight(M), 2*N >= M.
% namedFocal :- focalCountry(_).
% someFocalNominee :- focalNominee(_).
% 1 { electedFocal(C) : focalNominee(C) } 1 :- not namedFocal, someFocalNominee.
% free election: every board country is a nominee, the solver elects
% exactly one — without this the unconditional choice below ranges
% over an empty set and 1{}1 makes the whole program UNSAT.
focalNominee(C) :- country(C).
1 { electedFocal(C) : focalNominee(C) } 1.
protagonist(C) :- electedFocal(C).
:- focalCountry(C), not country(C).
#show focalCountry(@pddl(C)) : protagonist(C).

%% ---- roles: the antagonist (record-gated election) ---------------------
antagonist(C) :- antagonistCountry(C).
contested(A,B) :- observedCoop(A,B,C1), observedCoop(B,A,C2),
                  observedTotal(A,B,T1), observedTotal(B,A,T2),
                  T1 + T2 >= 40, 3*(C1 + C2) < 2*(T1 + T2).
namedAntagonist :- antagonistCountry(_).
antagonistNominee(A) :- protagonist(F), contested(A,F), country(A), A != F.
someNominee :- antagonistNominee(_).
1 { electedAntagonist(A) : antagonistNominee(A) } :- not namedAntagonist, someNominee.
antagonist(C) :- electedAntagonist(C).
:- antagonistCountry(C), not country(C).
:- antagonistCountry(_), not protagonist(_).
:- antagonistCountry(C), protagonist(C).
#show antagonistCountry(@pddl(C)) : antagonist(C).

%% ---- roles: the supporting cast (record-gated election) ----------------
supporter(C) :- allyCountry(C).
:- allyCountry(C), not country(C).
:- allyCountry(_), not protagonist(_).
:- allyCountry(C), protagonist(C).
:- supporter(C), antagonist(C).
namedAlly :- allyCountry(_).
supporterNominee(C) :- protagonist(F), momentum(C,F), country(C), C != F, not antagonist(C).
{ electedSupporter(C) : supporterNominee(C) } :- not namedAlly.
supporter(C) :- electedSupporter(C).
#show supporterCountry(@pddl(C)) : supporter(C).

#show drivenBy/2.

%% ========================================================================
#program step(t).

%% ---- interface fills at the beat's state -------------------------------
economy(C,X,t)  :- numval(variable(("economy",C)), X, t).
capacity(C,X,t) :- economy(C,X,t).
tie(S,T,t) :- holds2(F,S,T,t), tieRel(F).
tie(S,T,t) :- holds2(F,T,S,t), tieRel(F).
stanceAt(S,T,R,t) :- holds2(L,S,T,t), ladderRank(L,R).
pressureStanding(S,T,t) :- liveMark("mobilized",S,T,t).
pressureStanding(S,T,t) :- liveMark("sanctions",S,T,t).
pressureStanding(S,T,t) :- holds2("in_conflict",S,T,t).

% directed := the actor-on-actor projection of event2/event3 (join_war
% carries its own actor->beneficiary reading). dyad stays the internal
% name the topical families below are written against.
dyad(N,S,T,t) :- event2(N,S,T,t), country(S), country(T), not dyadExempt(N).
dyad(N,S,T,t) :- event3(N,S,T,X,t), country(S), country(T), not dyadExempt(N).
dyad("join_war",X,S,t) :- event4("join_war",X,S,T,P,t).
directed(N,S,T,t) :- dyad(N,S,T,t).

% the relief templates' truth condition, shown for the renderer
moodSettled(t) :- event3("deescalate_relief",S,T,P,t), holds2("discontent",P,T,t-1).
moodSettled(t) :- event3("lift_sanctions",S,T,P,t),    holds2("discontent",P,T,t-1).
moodSettled(t) :- event3("withdraw_relief",S,T,P,t),   holds2("discontent",P,T,t-1).
#show moodSettled/1.

%% ==================== conciliation: the driver menu =====================
% the gated beats: a conciliatory dyad beat, and a mediation with its
% broker
thawBeat(S,T,t)     :- dyad(N,S,T,t), thawClass(N).
thawBeat(S,T,t)     :- dyad(N,S,T,t), talkClass(N).
brokerBeat(M,S,T,t) :- event3("mediate",M,S,T,t).
brokerBeat(M,S,T,t) :- event3("mediate_conflict",M,S,T,t).

% the pair made peace on stage at t, either direction
pairCalm(S,T,t) :- dyad(N,S,T,t), settlingClass(N).
pairCalm(S,T,t) :- dyad(N,T,S,t), settlingClass(N).

% a pressure told at TT whose pair has SINCE settled is closed as of t
quarrelClosed(A,B,TT,t) :- escBeat(A,B,TT), pairCalm(A,B,TS), TT < TS, TS < t.

% standing pressure expires the same way: a mark that stood through the
% settling beat and untouched since is STEPPED OVER
steppedOver(F,S,T,t) :- pairCalm(S,T,t), holds2(F,S,T,t), pressureMark(F).
steppedOver(F,S,T,t) :- steppedOver(F,S,T,t-1), holds2(F,S,T,t).
liveMark(F,S,T,t)    :- holds2(F,S,T,t), pressureMark(F), not steppedOver(F,S,T,t).

% --- the drivers ---
thawDriver(S,T,told_pressure(T,S),t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(T,S,TT,t).
thawDriver(S,T,own_campaign(S,T),t)  :- thawBeat(S,T,t), dyad(N,S,T,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(S,T,TT,t).
chainEdge(TT,t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(T,S,TT,t).
chainEdge(TT,t) :- thawBeat(S,T,t), dyad(N,S,T,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(S,T,TT,t).

thawDriver(S,T,under_sanctions(T,S),t) :- thawBeat(S,T,t),
                                   liveMark("sanctions",T,S,t-1).
thawDriver(S,T,gunpoint(T,S),t)        :- thawBeat(S,T,t),
                                   liveMark("mobilized",T,S,t-1).

thawDriver(S,T,stake(S,T),t) :- thawBeat(S,T,t), affiliativeStake(S,T).
thawDriver(S,T,stake(T,S),t) :- thawBeat(S,T,t), affiliativeStake(T,S).

foe(S,U,t) :- holds2("hostile",S,U,t-1), country(S).
foe(S,U,t) :- holds2("in_conflict",S,U,t-1), country(S).
foe(S,U,t) :- holds2("mobilized",U,S,t-1), country(S).
foe(S,U,t) :- holds2("occupies",U,S,t-1), country(S).
thawDriver(S,T,common_foe(U),t) :- thawBeat(S,T,t), foe(S,U,t), foe(T,U,t),
                            U != S, U != T.

thawDriver(S,T,mutual_friend(U),t) :- thawBeat(S,T,t), friendlyTie(S,U,t),
                               friendlyTie(T,U,t), holds1("major_power",U,t-1),
                               U != S, U != T.

thawDriver(S,T,encircled(S),t) :- thawBeat(S,T,t), 3 <= #count{ U : foe(S,U,t) }.

thawDriver(S,T,mutual_hurt(S,T),t) :- thawBeat(S,T,t), economy(S,X,t-1), X <= 3,
                               economy(T,Y,t-1), Y <= 3.

thawDriver(S,T,told_losses(S),t) :- thawBeat(S,T,t), economy(S,X0,0),
                             economy(S,X1,t-1), X1 < X0.

thawDriver(S,T,new_leadership(S),t) :- thawBeat(S,T,t),
                                event2("government_falls",S,P,TT), TT < t.
thawDriver(S,T,new_leadership(T),t) :- thawBeat(S,T,t),
                                event2("government_falls",T,P,TT), TT < t.
chainEdge(TT,t) :- thawBeat(S,T,t), event2("government_falls",S,_,TT), TT < t.
chainEdge(TT,t) :- thawBeat(S,T,t), event2("government_falls",T,_,TT), TT < t.

thawDriver(S,T,reciprocity(T),t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                             thawClass(N), TT < t, motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                             thawClass(N), TT < t, motiveDriven(TT).

thawDriver(S,T,second_front(S,U),t) :- thawBeat(S,T,t),
                                holds2("in_conflict",S,U,t-1), U != T.

% T is embattled by U, so S can afford to warm to T -- but ONLY where U
% is not S's own friend. Unguarded, this licensed "with Israel's war
% raging, the United States extends aid to Iran": the driver read the war
% and never asked whose side S is on.
thawDriver(S,T,embattled(T,U),t) :- thawBeat(S,T,t),
                             holds2("in_conflict",T,U,t-1), U != S,
                             not holds2("initiated",T,U,t-1),
                             not friendlyTie(S,U,t).

thawDriver(S,T,trade_tie(S,T),t)  :- thawBeat(S,T,t), holds2("partners",S,T,t-1).
thawDriver(S,T,treaty_tie(S,T),t) :- thawBeat(S,T,t), holds2("allied",S,T,t-1).
thawDriver(S,T,lifeline(S,T),t)   :- thawBeat(S,T,t), holds2("dependent",S,T,t-1).
thawDriver(S,T,lifeline(T,S),t)   :- thawBeat(S,T,t), holds2("dependent",T,S,t-1).

thawDriver(S,T,aid_tie(S,T),t) :- thawBeat(S,T,t), holds2("aid",S,T,t-1).
thawDriver(S,T,aid_tie(T,S),t) :- thawBeat(S,T,t), holds2("aid",T,S,t-1).

thawDriver(S,T,occupation(S,T),t) :- thawBeat(S,T,t), holds2("occupies",S,T,t-1).
thawDriver(S,T,occupation(T,S),t) :- thawBeat(S,T,t), holds2("occupies",T,S,t-1).

friendlyTie(S,U,t) :- holds2("partners",S,U,t-1), country(S), country(U).
friendlyTie(S,U,t) :- holds2("allied",S,U,t-1), country(S), country(U).
thawDriver(S,T,allys_peace(U),t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,U,T,TT), thawClass(N), TT < t, motiveDriven(TT).
thawDriver(S,T,allys_peace(U),t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,T,U,TT), thawClass(N), TT < t, motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,U,T,TT), thawClass(N), TT < t, motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,T,U,TT), thawClass(N), TT < t, motiveDriven(TT).

thawDriver(S,T,standing_claim(T,S),t) :- thawBeat(S,T,t), holds2("demanded",T,S,t-1).

% the plea on record: T has appealed to S for support, so S's warmth
% toward T rides a stated reason (v20 — answer_appeal's own driver,
% and any other thaw on the dyad may cite it too)
thawDriver(S,T,appeal_on_record(T,S),t) :- thawBeat(S,T,t), holds2("appealed",T,S,t-1).

thawDriver(S,T,reform(T),t) :- thawBeat(S,T,t), holds1("reformed",T,t-1).

thawDriver(S,T,record_momentum(S,T),t) :- thawBeat(S,T,t), momentum(S,T).

% the credit names the broker whose channel the thaw actually rides:
% a later closure of the dyad's talks SPENDS an earlier brokering
% (Ukraine's channel, slammed shut at beat 2, cannot carry beat 4),
% and an earlier broker never outranks a later one
brokered(M,S,T,TT) :- brokerBeat(M,S,T,TT).
brokered(M,S,T,TT) :- brokerBeat(M,T,S,TT).
channelDark(S,T,t) :- holds2("talks",S,T,t-1), not holds2("talks",S,T,t).
brokerSpent(S,T,TT,t) :- brokered(_,S,T,TT), thawBeat(S,T,t),
                         channelDark(S,T,T2), TT < T2, T2 < t.
brokerSpent(S,T,TT,t) :- brokered(_,S,T,TT), thawBeat(S,T,t),
                         brokered(_,S,T,TT2), TT < TT2, TT2 < t.
thawDriver(S,T,brokered_channel(M),t) :- thawBeat(S,T,t), brokered(M,S,T,TT),
                                         TT < t, not brokerSpent(S,T,TT,t).
chainEdge(TT,t) :- thawBeat(S,T,t), brokered(_,S,T,TT), TT < t,
                   not brokerSpent(S,T,TT,t).

thawDriver(S,T,strain(S),t) :- thawBeat(S,T,t), economy(S,X,t-1), X <= 1.
unquiet("discontent"). unquiet("protesting"). unquiet("uprising"). unquiet("repressed").
thawDriver(S,T,strain(S),t) :- thawBeat(S,T,t), unquiet(U), holds2(U,P,S,t-1).

thawDriver(S,T,thread(S,T),t) :- thawBeat(S,T,t), interacted(S,T,TT), TT < t,
                          motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), interacted(S,T,TT), TT < t, motiveDriven(TT).

driven(S,T,t) :- thawDriver(S,T,_,t).
drivenBy(t,R) :- thawDriver(_,_,R,t).

% --- the broker's reasons ---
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
chainEdge(TT,t) :- brokerBeat(_,S,T,t), interacted(S,T,TT), TT < t, motiveDriven(TT).
brokerDriver(M,broker_neighbor(M,X),t) :- brokerBeat(M,S,T,t),
                                  holds2("adjacent",M,X,t-1), disputantOf(X,S,T).
brokerDriver(M,broker_lifeline(M,X),t) :- brokerBeat(M,S,T,t),
                                  holds2("dependent",M,X,t-1), disputantOf(X,S,T).
brokerDriven(M,t) :- brokerDriver(M,_,t).
drivenBy(t,R) :- brokerDriver(_,R,t).

% --- the coercive register's reasons (shown, never gated) ---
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
drivenBy(t,diversion(S))         :- escBeat(S,T,t), unquiet(U), holds2(U,P,S,t-1).
drivenBy(t,standing_claim(S,T))  :- escBeat(S,T,t), holds2("demanded",S,T,t-1).
drivenBy(t,occupied(T,S))        :- escBeat(S,T,t), holds2("occupies",T,S,t-1).
drivenBy(t,ally_solidarity(U))   :- escBeat(S,T,t), friendlyTie(S,U,t),
                                    foe(U,T,t), U != T.
drivenBy(t,arming_enemy(T,U))    :- escBeat(S,T,t), holds2("aid",T,U,t-1), foe(S,U,t).

concilBeat(S,T,t) :- event2("concede_demand",S,T,t), country(S), country(T).
concilBeat(S,T,t) :- event2("concede_under_duress",S,T,t), country(S), country(T).
concilBeat(S,T,t) :- event3("yield_to_pressure",S,T,P,t), country(S), country(T).
concilBeat(S,T,t) :- event2("surrender",S,T,t), country(S), country(T).
drivenBy(t,told_pressure(T,S))   :- concilBeat(S,T,t), dyad(N,T,S,TT),
                                    escalationLevel(N,L), L >= 2, TT < t,
                                    not quarrelClosed(T,S,TT,t).
chainEdge(TT,t)                  :- concilBeat(S,T,t), dyad(N,T,S,TT),
                                    escalationLevel(N,L), L >= 2, TT < t,
                                    not quarrelClosed(T,S,TT,t).
drivenBy(t,under_sanctions(T,S)) :- concilBeat(S,T,t), liveMark("sanctions",T,S,t-1).
drivenBy(t,gunpoint(T,S))        :- concilBeat(S,T,t), liveMark("mobilized",T,S,t-1).
drivenBy(t,standing_claim(T,S))  :- concilBeat(S,T,t), holds2("demanded",T,S,t-1).

patronBeat(S,T,U,t) :- event3("sustain_ally",S,T,U,t).
patronBeat(S,T,U,t) :- event3("arm_ally",S,T,U,t).
patronBeat(S,T,U,t) :- event3("arm_partner",S,T,U,t).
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

drivenBy(t,opportunism(S,T))     :- escBeat(S,T,t), economy(T,X,t-1), X <= 1.
drivenBy(t,betrayal(T))          :- escBeat(S,T,t),
                                    event2("renounce_alliance",T,S,TT), TT < t.
drivenBy(t,betrayal(T))          :- escBeat(S,T,t),
                                    event3("defect_to",T,S,U,TT), TT < t.
chainEdge(TT,t)                  :- escBeat(S,T,t),
                                    event2("renounce_alliance",T,S,TT), TT < t.
chainEdge(TT,t)                  :- escBeat(S,T,t),
                                    event3("defect_to",T,S,_,TT), TT < t.

% the mediation gate stays domain-derived: a broker beat is not a
% `directed` dyad, so the engine's conciliation gate cannot reach it.
% Family renamed motive -> motivation (pool p_motive).
implausibility(motivation, statesmanship_from_nowhere(M,S,T), t, 4) :-
    brokerBeat(M,S,T,t), not brokerDriven(M,t).

%% ==================== coherence: the coher family =======================
% conciliation needs a source of pressure (bolt and episodic are the
% engine's contact/continuity families now; capitulation and
% groundless_campaign stay here)
pressed(S,T,t) :- dyad(N,T,S,TT), escalationLevel(N,L), L >= 2, TT < t.
pressed(S,T,t) :- liveMark("sanctions",T,S,t-1).
pressed(S,T,t) :- holds2("hostile",T,S,0).
pressed(S,T,t) :- holds2("in_conflict",T,S,0).
pressed(S,T,t) :- liveMark("mobilized",T,S,t-1).
implausibility(coher, capitulation(S,T), t, 8) :-
    event2(N,S,T,t), concessionClass(N), country(S), country(T), not pressed(S,T,t).

% a campaign (the engine's shared `campaign` shape) with no adversarial
% stake behind it and no provocation is theater -- unless a stated
% premise supplies the stake the record cannot see
implausibility(coher, groundless_campaign(S,T), t, 7) :-
    campaign(S,T,t), not adversarialStake(S,T), not pressed(S,T,t),
    not premiseCampaign(S,T).

% demanding what you already have: the pair settled on stage, nothing
% since reopened the quarrel, and S now opens a coercive demand anyway.
% quarrelClosed already reads this direction for the DRIVER menu (a
% closed quarrel stops justifying a thaw); until now nothing read it as a
% PRICE, so past flip_flop's two-beat window re-escalating into a
% settlement was free. Lands in p_coher so it cannot be paid out of
% p_dynam's slack.
reopened(S,T,TS,t) :- pairCalm(S,T,TS), escBeat(S,T,TM), TS < TM, TM < t.
reopened(S,T,TS,t) :- pairCalm(S,T,TS), escBeat(T,S,TM), TS < TM, TM < t.
settledSince(S,T,t) :- pairCalm(S,T,TS), TS < t, not reopened(S,T,TS,t).
implausibility(coher, moot_demand(N,S,T), t, 5) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, settledSince(S,T,t).

%% ===================== dynamics: the dynam family =======================
% every thaw-class beat steps the pair down, plus ceasefire, stand-down
% and the capitulation folds
deescalationBeat(S,T,t) :- dyad(N,S,T,t), thawClass(N).
deescalationBeat(S,T,t) :- event2("ceasefire",S,T,t).
deescalationBeat(S,T,t) :- event2("demobilize",S,T,t).
deescalationBeat(S,T,t) :- event2("surrender",S,T,t).
deescalationBeat(S,T,t) :- event2("concede_demand",S,T,t).
deescalationBeat(S,T,t) :- event2("concede_under_duress",S,T,t).
deescalationBeat(S,T,t) :- event3("yield_to_pressure",S,T,P,t).

% flip_flop: re-escalating within two beats of a de-escalation (either
% direction on the pair) or of the pair's own mediation. Family dynam.
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, deescalationBeat(S,T,TT), TT >= t-2, TT < t.
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, deescalationBeat(T,S,TT), TT >= t-2, TT < t.
brokeredPair(S,T,t) :- event3("mediate",M,S,T,t).
brokeredPair(S,T,t) :- event3("mediate_conflict",M,S,T,t).
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, brokeredPair(S,T,TT), TT >= t-2, TT < t.
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, brokeredPair(T,S,TT), TT >= t-2, TT < t.

ceasefireBetween(S,T,t) :- event2("ceasefire",S,T,t).
ceasefireBetween(S,T,t) :- event2("ceasefire",T,S,t).
implausibility(dynam, truce_broken(S,T), t, 6) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 3, ceasefireBetween(S,T,TT), TT >= t-3, TT < t.

conflictStarted(S,T,t) :- holds2("in_conflict",S,T,t), not holds2("in_conflict",S,T,t-1).
implausibility(dynam, blitz_peace(S,T), t, 3) :-
    ceasefireBetween(S,T,t), conflictStarted(S,T,TT), TT >= t-1, TT < t.

% a coercive move is answered once the target moves on the pair in a
% later beat, or the pair stands down (dangling in check(t) charges
% what still dangles)
answered(S,T,TT) :- dyad(_,T,S,t), dyad(_,S,T,TT), TT < t.
answered(S,T,TT) :- deescalationBeat(S,T,t),  dyad(N,S,T,TT), TT < t,
                    escalationLevel(N,L), L < 4.
answered(S,T,TT) :- event2("ceasefire",S,T,t), dyad(_,S,T,TT), TT < t.
answered(S,T,TT) :- deescalationBeat(T,S,t),  dyad(_,S,T,TT), TT < t.

%% =================== rationality: the rational family ==================
% (kick_when_down and own_goal are the engine's selfinterest family; the
% rest stay here -- they read named CAMEO classes and the economy fluent)
implausibility(rational, punish_concession(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2,
    event2("concede_demand",T,S,TT), TT >= t-2, TT < t.
implausibility(rational, punish_concession(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2,
    event2("concede_under_duress",T,S,TT), TT >= t-2, TT < t.

capitulated(S,T,t) :- event2("concede_demand",S,T,t).
capitulated(S,T,t) :- event2("concede_under_duress",S,T,t).
capitulated(S,T,t) :- event2("surrender",S,T,t).
implausibility(rational, lurch(S,T), t, 6) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 3, capitulated(S,T,TT), TT >= t-2, TT < t.

implausibility(rational, wartime_recovery(C), t, 2) :-
    event1("recover",C,t), holds2("in_conflict",C,B,t-1).

implausibility(rational, upstream_aid(S,T), t, 7) :-
    event2("provide_aid",S,T,t),    economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event2("answer_appeal",S,T,t),  economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event3("sustain_ally",S,T,P,t), economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event3("arm_ally",S,T,P,t),     economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event3("arm_partner",S,T,P,t),  economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.

warSupport(S,U,t) :- event3("sustain_ally",S,T,U,t).
warSupport(S,U,t) :- event3("arm_ally",S,T,U,t).
warSupport(S,U,t) :- event3("arm_partner",S,T,U,t).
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

implausibility(rational, coerce_stake(S,T), t, 5) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, affiliativeStake(S,T), not pressed(S,T,t).

% warming to your friend's live enemy. cross_purposes above covers the
% patron classes (arm_ally/arm_partner/sustain_ally/back_ally/
% join_war) but reads
% warSupport, which the plain conciliatory register never enters -- so
% provide_aid, forge_ties and form_alliance could cross a war front for
% free. Weight 6 saturates p_rational: a story may tell this, but then
% nothing else in the pool.
implausibility(rational, wrong_side(N,S,T,U), t, 6) :-
    dyad(N,S,T,t), thawClass(N), holds2("in_conflict",T,U,t-1),
    friendlyTie(S,U,t), U != S, U != T.

reliefBeat(S,T,t) :- event3("deescalate_relief",S,T,P,t).
reliefBeat(S,T,t) :- event3("lift_sanctions",S,T,P,t).
reliefBeat(S,T,t) :- event3("withdraw_relief",S,T,P,t).
implausibility(rational, leverage_for_nothing(S,T), t, 5) :-
    reliefBeat(S,T,t), motive(S, variable((F,T)), W), W > 0,
    not holds(variable((F,T)), value(variable((F,T)),true), t).

%% ================== IR doctrine: the doctrine family ====================
% named theories, no domain-independent analog -- stays topical entire
implausibility(doctrine, unripe_peace(S,T), t, 3) :-
    event2("ceasefire",S,T,t), economy(S,XS,t-1), economy(T,XT,t-1), XS >= 4, XT >= 4.

climbDown(S,T,t) :- event2("concede_demand",S,T,t).
climbDown(S,T,t) :- event2("concede_under_duress",S,T,t).
climbDown(S,T,t) :- event2("deescalate",S,T,t).
hurt(S,TT,t) :- economy(S,X1,TT), economy(S,X2,t-1), X2 < X1.
loudTalk(S,T,TT) :- event2("threaten",S,T,TT).
loudTalk(S,T,TT) :- event2("demand",S,T,TT).
loudTalk(S,T,TT) :- event2("press_demands",S,T,TT).
implausibility(doctrine, audience_cost(S,T), t, 5) :-
    climbDown(S,T,t), loudTalk(S,T,TT), TT >= t-3, TT < t, not hurt(S,TT,t).

% the ultimatum that evaporated. audience_cost above prices the SAME
% actor's visible climb-down; it says nothing when the loud talker never
% climbs down because the OTHER side resolves the quarrel -- so a
% grievance stated on the record could dissolve into a settlement at no
% cost to the actor who staked its credibility on it. The T2 > TT guard
% is the point: a concession the pair made BEFORE the demand cannot
% retroactively justify it.
gotConcession(S,T,TT) :- loudTalk(S,T,TT), concilBeat(T,S,T2), T2 > TT.
gotConcession(S,T,TT) :- loudTalk(S,T,TT), reliefBeat(T,S,T2), T2 > TT.

implausibility(doctrine, abandonment(A,B), t, 4) :-
    event2("renounce_alliance",A,B,t), holds2("in_conflict",B,C,t-1).
implausibility(doctrine, abandonment(A,B), t, 4) :-
    event3("defect_to",A,B,C,t), holds2("in_conflict",B,D,t-1).

implausibility(doctrine, gunboat(N,S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,4),
    holds1("major_power",S,t-1), not holds1("revisionist",S,t-1),
    not holds2("sanctions",S,T,t-1).

%% ========================= the abduction menu ===========================
% a posited premise is a driver like any other (the engine owns the
% posit choice, the necessity minimize, the coverage floor)
premiseDriver(S,T,quiet_understanding(S,T),t) :- thawBeat(S,T,t),
                                        posit(quiet_understanding(S,T)).
premiseDriver(S,T,quiet_understanding(T,S),t) :- thawBeat(S,T,t),
                                        posit(quiet_understanding(T,S)).
premiseDriver(S,T,domestic_turn(S),t)         :- thawBeat(S,T,t),
                                        posit(domestic_turn(S)).
premiseDriver(S,T,hidden_grievance(S,T),t)    :- escBeat(S,T,t),
                                        posit(hidden_grievance(S,T)).
premiseDriver(S,T,domestic_hardening(S),t)    :- escBeat(S,T,t),
                                        posit(domestic_hardening(S)).
driven(S,T,t) :- premiseDriver(S,T,_,t), thawBeat(S,T,t).
drivenBy(t,A) :- premiseDriver(_,_,A,t).

% Reiter's justification: the telling must not rebut its own premise
:- posit(domestic_turn(S)), escBeat(S,_,t).
:- posit(quiet_understanding(S,T)), escBeat(S,T,t).
:- posit(quiet_understanding(S,T)), escBeat(T,S,t).
:- posit(hidden_grievance(S,T)), thawBeat(S,T,t).
:- posit(domestic_hardening(S)), thawBeat(S,_,t).

%% ========================= the supporting cast ==========================
% the ticket: help in any register (the engine owns the depth/spine
% objectives; helpBeat/spineHelp/disloyal read named classes, so they
% stay here, and the supporter's own bid rides the engine's @3 tier)
helpBeat(C,t) :- patronBeat(C,F,U,t), protagonist(F).
helpBeat(C,t) :- event2("provide_aid",C,F,t), protagonist(F).
helpBeat(C,t) :- event2("answer_appeal",C,F,t), protagonist(F).
helpBeat(C,t) :- dyad("form_alliance",C,F,t), protagonist(F).
helpBeat(C,t) :- dyad("form_alliance",F,C,t), protagonist(F).
helpBeat(C,t) :- brokerBeat(C,S,T,t), protagonist(S).
helpBeat(C,t) :- brokerBeat(C,S,T,t), protagonist(T).
helpBeat(C,t) :- dyad(N,C,A,t), escalationLevel(N,L), L >= 2,
                 antagonist(A), not supportiveDyad(N).
supportiveDyad("arm_ally"). supportiveDyad("arm_partner").
spineHelp(C,t) :- patronBeat(C,F,U,t), protagonist(F), antagonist(U).
spineHelp(C,t) :- brokerBeat(C,S,T,t), protagonist(S), antagonist(T).
spineHelp(C,t) :- brokerBeat(C,S,T,t), protagonist(T), antagonist(S).
spineHelp(C,t) :- dyad(N,C,A,t), escalationLevel(N,L), L >= 2,
                 antagonist(A), not supportiveDyad(N).
disloyal(C,t) :- dyad(N,C,F,t), escalationLevel(N,L), L >= 2,
                 protagonist(F), not supportiveDyad(N).
disloyal(C,t) :- patronBeat(C,A,U,t), antagonist(A).
disloyal(C,t) :- event2("provide_aid",C,A,t), antagonist(A).
disloyal(C,t) :- event2("answer_appeal",C,A,t), antagonist(A).
disloyal(C,t) :- dyad("form_alliance",C,A,t), antagonist(A).
disloyal(C,t) :- dyad("form_alliance",A,C,t), antagonist(A).
:- supporter(C), disloyal(C,t).

%% ---- the opposition ticket's domain hook -------------------------------
% the engine runs the clash ticket (hasClash over roleClash); this file
% disqualifies a clash the protagonist buys off within two beats --
% scripted opposition punches no ticket
dismissedClash(A,TT) :- roleClash(A,TT), event2("concede_demand",F,A,T2),
                        protagonist(F), T2 > TT, T2 <= TT+2.
dismissedClash(A,TT) :- roleClash(A,TT), event2("concede_under_duress",F,A,T2),
                        protagonist(F), T2 > TT, T2 <= TT+2.

%% ========================================================================
#program check(t).

%% ---- the budget pools (the engine caps each; freq scales with t) -------
poolCap(p_coher,    b_coher,      t) :- query(t).
poolCap(p_dynam,    b_dynam,      t) :- query(t).
poolCap(p_rational, b_rational,   t) :- query(t).
poolCap(p_freq,     b_freq + 2*t, t) :- query(t).
poolCap(p_motive,   b_motive,     t) :- query(t).
poolCap(p_doctrine, b_doctrine,   t) :- query(t).

%% ---- coher charge judged at the horizon --------------------------------
% dead-end mediation: a disputant that never acts on its own ANYWHERE in
% the telling is a prop; brokering a dispute where one side is a prop
% reaches off-record purely for breadth -- the opened channel leads
% nowhere (the classic "mediate a background hostility to farm a new
% counterpart" move). Whole-story, so query-gated; charged in the coher
% pool, where (with b_coher) an off-record mediation can no longer also
% carry a dangling beat. Mediations that set up real, recurring action
% are untouched, since both sides then act.
everActs(C) :- actor(C,TT).
implausibility(coher, prop_mediation(M,S,T), TT, 4) :-
    query(t), brokerBeat(M,S,T,TT), not everActs(S).
implausibility(coher, prop_mediation(M,S,T), TT, 4) :-
    query(t), brokerBeat(M,S,T,TT), not everActs(T).

%% ---- dynam charges judged at the horizon -------------------------------
% escalation that dangles: a coercive move the target never answers.
% The last two beats get a REDUCED rate (their answer may fall past the
% horizon).
% ...a COVERT move is exempt: the target never saw it, so it owes no
% answer (covertNow/1 is the v4 perception layer's read-back; #defined
% below keeps the exemption inert on engines without that layer)
#defined covertNow/1.
implausibility(dynam, dangling(N,S,T), TT, 5) :-
    query(t), dyad(N,S,T,TT), escalationLevel(N,L), L >= 2,
    not answered(S,T,TT), not covertNow(TT), TT <= t-2.
implausibility(dynam, dangling(N,S,T), TT, 2) :-
    query(t), dyad(N,S,T,TT), escalationLevel(N,L), L >= 2,
    not answered(S,T,TT), not covertNow(TT), TT > t-2.

% the loaded gun: the pair made peace on stage, yet forces massed
% BEFORE the settlement still stand trained at the close
implausibility(dynam, loaded_gun(A,B), t, 3) :-
    query(t), pairCalm(A,B,TS), holds2("mobilized",A,B,TS),
    holds2("mobilized",A,B,t).

%% ---- doctrine charge judged at the horizon -----------------------------
% Fearon's audience cost, completed: S stated a demand on the record, the
% pair then settled, and S never extracted a concession for it. Whole-
% story (the settlement may fall any number of beats later), so
% query-gated and charged at the loud beat.
implausibility(doctrine, cheap_talk(S,T), TT, 4) :-
    query(t), loudTalk(S,T,TT), pairCalm(S,T,TS), TS > TT,
    not gotConcession(S,T,TT).

%% ---- the supporting cast's ticket and bid ------------------------------
hasHelped(C) :- helpBeat(C,_).
:- query(t), supporter(C), not hasHelped(C).
engagedSupporter(C) :- supporter(C), spineHelp(C,_).
:- query(t), electedSupporter(C), not engagedSupporter(C).
#maximize { 2@3,C : engagedSupporter(C) }.
% ...and a per-beat term, mirroring the antagonist's answeredSpine: with
% the C-keyed bid alone, three supporter beats scored exactly what one
% did, so a broker could open a channel in beat 1 and vanish. Keyed on
% (C,TT) -- O(cast x horizon), not the 4-tuple the note below warns about.
#maximize { 1@3,C,TT : spineHelp(C,TT) }.

%% ---- diversity features: the topic's tonal axes ------------------------
% The engine's features.lp carries the generic axes and #shows
% feature/2; these read this topic's tonal vocabulary (actionSign, the
% stance ladder), so they live here. Same discipline as the engine
% module: pure read-out, no constraint, no objective -- and aggregate
% keys stay O(horizon): the beat-sign projection counts BEATS, because
% keying on raw (TT,C,SS,T2) tuples makes the assignment aggregate
% enumerate a candidate value per possible subset of thousands of
% candidates (the grounding blowup of 2026-07).
% The featureAxis facts enrol each axis in the engine's behaviour
% contract (features.lp): name one to --spread and the solver
% enumerates scenarios distinct on it.
featureAxis(coercive_beats; conciliatory_beats; net_stance_drift;
            opening_sign; terminal_sign).

beatSign(TT,G) :- directed(C,_,_,TT), actionSign(C,G).

% [FREE] count of coercive (sign-pos) beats
feature(coercive_beats, N) :- query(t), N = #count{ TT : beatSign(TT,pos) }.

% [FREE] count of conciliatory (sign-neg) beats
feature(conciliatory_beats, N) :- query(t), N = #count{ TT : beatSign(TT,neg) }.

% [FREE] net stance drift over the telling: escalations minus deescalations
feature(net_stance_drift, V) :- query(t),
    V = #sum{ 1,SS,T2,TT : upshift(SS,T2,TT) ; -1,SS,T2,TT : downshift(SS,T2,TT) }.

% [FREE] sign of the opening beat (categorical: pos/neg)
feature(opening_sign, G) :- query(t),
    directed(C,SS,T2,TF), actionSign(C,G), TF = #min{ TT : acted(TT) }.

% [FREE] sign of the closing beat (categorical: pos/neg)
feature(terminal_sign, G) :- query(t),
    directed(C,SS,T2,TL), actionSign(C,G), TL = #max{ TT : acted(TT) }.

%% ---- diversity features: the analyst axes ------------------------------
% The tonal axes above read the telling's texture; these read it the
% way a scenario exercise is briefed -- how the focal quarrel ends, how
% it closed, who else stepped in. Each maps to a named IR question the
% way the doctrine family's charges do. Values are compound terms
% naming their participants -- mediated(M,F,A), tense(F,A) -- which
% the engine's Scenario._value renders unwrapped; spreading on an axis
% therefore also separates tellings that differ only on WHO fills the
% reading, which is the analyst's notion of different too. Same
% discipline again: pure read-out, query-guarded, aggregate keys
% O(horizon). All three are undefined when the record elects no
% antagonist (the feature table shows a dot) -- spreading on them
% presumes a focal quarrel.
featureAxis(focal_terminal_relation; settlement_mode; third_party_entry).

% the two principals and everyone else, shared by the axes below
focalSide(C)  :- protagonist(C).
focalSide(C)  :- antagonist(C).
thirdParty(X) :- country(X), not focalSide(X).

% [FREE] where the focal pair STANDS when the story closes -- war-
% termination's first question: same beats, different end-state is a
% different scenario. The pair's ladder rung when it sits above
% neutral (exactly one level holds, and a standing tie does not soften
% an open quarrel: allied-and-hostile reads hostile), else the warmest
% standing tie, else neutral. The value NAMES the pair --
% tense(united_states, iran), protagonist first (every scale relation
% is symmetric, so the order is convention, not direction) -- so the
% feature table reads self-contained even when the roles themselves
% vary across tellings. One emit rule per relation, because a function
% name cannot be a variable.
focalScale("in_conflict",3).  focalScale("hostile",2).   focalScale("tense",1).
focalScale("neutral",0).
focalScale("talks",-1).       focalScale("partners",-2). focalScale("allied",-3).
focalRead(R) :- query(t), protagonist(F), antagonist(A), holds2(L,F,A,t), focalScale(L,R).
focalRead(R) :- query(t), protagonist(F), antagonist(A), holds2(L,A,F,t), focalScale(L,R).
focalHot(R)  :- focalRead(R), R > 0.
someFocalHot :- focalHot(_).
focalTerm(L) :- query(t), R = #max{ RR : focalHot(RR) }, focalScale(L,R).
focalTerm(L) :- query(t), not someFocalHot,
    R = #min{ RR : focalRead(RR) }, focalScale(L,R).
feature(focal_terminal_relation, in_conflict(F,A)) :-
    focalTerm("in_conflict"), protagonist(F), antagonist(A).
feature(focal_terminal_relation, hostile(F,A)) :-
    focalTerm("hostile"),     protagonist(F), antagonist(A).
feature(focal_terminal_relation, tense(F,A)) :-
    focalTerm("tense"),       protagonist(F), antagonist(A).
feature(focal_terminal_relation, neutral(F,A)) :-
    focalTerm("neutral"),     protagonist(F), antagonist(A).
feature(focal_terminal_relation, talks(F,A)) :-
    focalTerm("talks"),       protagonist(F), antagonist(A).
feature(focal_terminal_relation, partners(F,A)) :-
    focalTerm("partners"),    protagonist(F), antagonist(A).
feature(focal_terminal_relation, allied(F,A)) :-
    focalTerm("allied"),      protagonist(F), antagonist(A).

% [FREE] HOW the focal quarrel closed, if it did -- war termination's
% victory-or-negotiation distinction: the register of the pair's last
% closing beat, standing only while no focal re-escalation follows it.
% The value names the deciding actor:
%   capitulation(S)  a concession-class beat -- S is the side that yielded
%   mediated(M,F,A)  a settling beat a brokered channel preceded -- M is
%                    the broker of the LAST channel before the close,
%                    F and A the pair it brokered (protagonist first,
%                    the focal_terminal_relation convention, so the
%                    column reads self-contained when the roles vary
%                    across tellings)
%   mutual           a settling beat the pair reached on its own
%   none             no standing close -- or no on-stage quarrel at all
% (Any prior mediation of the pair counts as the channel; the driver
% menu's brokerSpent bookkeeping is pricing, not read-out.)
focalCalm(TT)      :- query(t), protagonist(F), antagonist(A), pairCalm(F,A,TT).
focalCapit(F,TT)   :- query(t), protagonist(F), antagonist(A), concilBeat(F,A,TT).
focalCapit(A,TT)   :- query(t), protagonist(F), antagonist(A), concilBeat(A,F,TT).
focalStorm(TT)     :- query(t), protagonist(F), antagonist(A), escBeat(F,A,TT).
focalStorm(TT)     :- query(t), protagonist(F), antagonist(A), escBeat(A,F,TT).
focalChannel(M,TT) :- query(t), protagonist(F), antagonist(A), brokered(M,F,A,TT).

focalClose(TT, capitulation(S)) :- focalCapit(S,TT).
channelBefore(TT)  :- focalCalm(TT), focalChannel(_,T2), T2 < TT.
lastChannel(TT,T2) :- focalCalm(TT), channelBefore(TT),
    T2 = #max{ TC : focalChannel(_,TC), TC < TT }.
focalClose(TT, mediated(M,F,A)) :- lastChannel(TT,T2), focalChannel(M,T2),
    protagonist(F), antagonist(A).
focalClose(TT, mutual)      :- focalCalm(TT), not channelBefore(TT).
someFocalClose     :- focalClose(_,_).
lastFocalClose(TT) :- someFocalClose, TT = #max{ T2 : focalClose(T2,_) }.
closeUndone        :- lastFocalClose(TT), focalStorm(TM), TM > TT.
focalStands        :- someFocalClose, not closeUndone.
feature(settlement_mode, M)    :- query(t), lastFocalClose(TT), focalClose(TT,M),
    not closeUndone.
feature(settlement_mode, none) :- query(t), protagonist(_), antagonist(_),
    not focalStands.

% [FREE] the deepest OUTSIDE entry into the focal quarrel -- the
% conflict-diffusion question: does it stay bilateral or
% internationalize, and how deep. none < diplomatic (a brokered
% channel) < material (aid, arms or backing to a principal) < combat
% (joining the war itself). The value names the entrant AND the side
% the entry served -- the FIRST country in at the deepest register,
% one per telling: the deepest register wins, the earliest beat there
% decides, and a beat carries one event. patron-of-the-protagonist and
% patron-of-the-antagonist are opposite scenarios, so material and
% combat carry the principal too:
%   diplomatic(M,F,A)     M brokered a channel between the pair -- no
%                         side to name (a broker serves both); F and A
%                         protagonist-first, the mediated convention
%   material(X,B)         X aided, armed or backed principal B
%   combat(X,B)           X joined the war for principal B
%   combat(X,against(V))  X joined a war ON principal V for an outsider
% patronBeat covers join_war too, so a combat entry also derives the
% material rung; the max keeps the deepest.
focalEntry(1,M,TT) :- focalChannel(M,TT).
focalEntry(2,X,TT) :- query(t), patronBeat(X,B,V,TT), thirdParty(X), focalSide(B).
focalEntry(3,X,TT) :- query(t), event4("join_war",X,V,B,P,TT), thirdParty(X), focalSide(B).
focalEntry(3,X,TT) :- query(t), event4("join_war",X,V,B,P,TT), thirdParty(X), focalSide(V).
someFocalEntry  :- focalEntry(_,_,_).
deepestEntry(D) :- someFocalEntry, D = #max{ DD : focalEntry(DD,_,_) }.
firstEntry(D,TT) :- deepestEntry(D), TT = #min{ T2 : focalEntry(D,_,T2) }.
feature(third_party_entry, diplomatic(M,F,A)) :- query(t), firstEntry(1,TT), focalEntry(1,M,TT),
    protagonist(F), antagonist(A).
feature(third_party_entry, material(X,B)) :- query(t), firstEntry(2,TT), focalEntry(2,X,TT),
    patronBeat(X,B,_,TT), focalSide(B).
feature(third_party_entry, combat(X,B))   :- query(t), firstEntry(3,TT), focalEntry(3,X,TT),
    event4("join_war",X,_,B,_,TT), focalSide(B).
feature(third_party_entry, combat(X,against(V))) :- query(t), firstEntry(3,TT), focalEntry(3,X,TT),
    event4("join_war",X,V,B,_,TT), focalSide(V), not focalSide(B).
feature(third_party_entry, none) :- query(t), protagonist(_), antagonist(_),
    not someFocalEntry.

%% ---- analyst axes, parked ----------------------------------------------
% Three more, implemented and commented out -- each earns a column, but
% the three above are the core cut. To enrol one, uncomment its block
% (rules AND featureAxis line); nothing else changes.

% [FREE] peak_intensity -- the hottest rung ANY beat reaches (0-4).
% Crisis bargaining treats how hot it got and where it ended as
% independent dimensions: brinkmanship-then-settlement and a simmer
% can share an end-state and are different scenarios.
% featureAxis(peak_intensity).
% feature(peak_intensity, V) :- query(t),
%     V = #max{ 0 ; L,TT : dyad(N,_,_,TT), escalationLevel(N,L) }.

% [FREE] realignment -- alliance-politics churn: how many beats redraw
% the alignment map. The abandonment/entrapment axis the doctrine
% family prices, read as a count.
% featureAxis(realignment).
% realignClass("form_alliance"). realignClass("defect_to").
% realignClass("renounce_alliance").
% feature(realignment, N) :- query(t),
%     N = #count{ TT : dyad(C,_,_,TT), realignClass(C) }.

% [FREE] domestic_dimension -- does domestic politics drive the board:
% a government falls, or a coercive beat fires with unrest at home
% behind it (the diversion driver). Diversionary-war theory's axis.
% featureAxis(domestic_dimension).
% domesticBeat(TT) :- event2("government_falls",_,_,TT).
% domesticBeat(TT) :- drivenBy(TT,diversion(_)).
% someDomesticBeat :- domesticBeat(_).
% feature(domestic_dimension, yes) :- query(t), someDomesticBeat.
% feature(domestic_dimension, no)  :- query(t), not someDomesticBeat.
