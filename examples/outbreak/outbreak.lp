%% outbreak.lp -- the outbreak-response topic: implements interface.lp for
%% the epidemic domain, and carries the irreducibly topical rules the
%% engine cannot own.
%%
%% Everything the engine (the polyscene encodings/) knows about this world
%% it reads through interface.lp; this file supplies those predicates and
%% then keeps:
%%   * the conciliation driver menu -- what counts as a REASON for an
%%     epidemic curve to bend, and for a border to reopen. This is the
%%     whole substance of the topic and it has no domain-independent form
%%   * the content halves of the shape families: coher's measure without
%%     cause and unforced relief, dynam's policy whipsaw and the
%%     seal-then-reopen sequence, rational's actor-consistency charges
%%   * the public-health doctrine family entire -- the International
%%     Health Regulations' notification duty and its Art. 43 proportion-
%%     ality rule, the barn-door finding on travel measures, the
%%     surveillance-first rule, equitable allocation, and Rose's
%%     prevention paradox: named doctrines with no domain-independent
%%     analog, so no false generality is attempted
%%   * the burden-gated role elections and the supporting cast
%%   * the abduction MENU and its rebuttals (the mechanism is engine's)
%%   * the budget POOLS and their caps
%%   * nine diversity AXES of its own (features.lp carries the seven
%%     generic ones and the behaviour contract): five tonal, four
%%     analyst-facing. Pure read-out, like the engine's
%%
%% Swap this file for macrofin.lp or geopolitics.lp to retarget the
%% engine; the polyscene encodings (interface.lp among them) never change.

%% the domain's budgets (the engine caps each pool at these; families
%% never trade off across pools). Loosen a register with -c b_freq=30.
%%
%% THESE ARE DERIVED, NOT GUESSED, and the derivation matters because a
%% cap set below a charge's weight does not price that charge -- it
%% PROHIBITS it, and a prohibition that calls itself a price is
%% indistinguishable from a rule that never fires. A probe over every
%% charge this file declares (force a model containing it; ask whether
%% one exists) found five of the six coherence charges and one of the
%% rationality charges structurally unreachable at the caps this topic
%% first inherited, because each pool also carries an ENGINE family that
%% almost every story pays into: `episodic` (4) lands in the coherence
%% pool whenever a telling opens a second thread, and `see_saw` (4) in
%% the dynamics pool whenever a curve reverses twice.
%%
%% So each cap is the engine family's standing charge plus the dearest
%% topical charge that is meant to be affordable ONCE:
%%
%%   p_coher     4 (episodic) + 6 (circular_aid, the dearest price) = 10
%%               ...which still leaves `unforced_relief` at 8 effectively
%%               prohibited (4 + 8 = 12), and that one is meant to be
%%   p_dynam     4 (see_saw)  + 6 (aid_reversed)                    = 10
%%   p_rational  0            + 7 (upstream_donation)               =  8
%%   p_doctrine  every doctrine charge is 4-6, so one fits and two rarely do
%%
%% Two charges of the same weight never fit together, which is the
%% intent: one implausible thing is a story, two is a different genre.
%%
%% At these caps the probe (`probe.py`) puts 23 of the 25 charges below
%% within reach on the offline board at horizon 10. Of the other two:
%% `unforced_relief` is UNSAT and meant to be -- at 8 it cannot coexist
%% with the episodic charge a telling almost always carries, which is
%% how a near-prohibition is spelled here; and `measure_without_cause`
%% is undecided rather than refuted, since it needs a country whose
%% whole neighbourhood has been cleared first, and the search for one
%% does not finish. Both are decisions on the record instead of numbers
%% nobody checked, which is the whole point of running the probe.
#const b_coher    = 10.
#const b_dynam    = 10.
#const b_rational = 8.
#const b_freq     = 6.   % scales: the freq pool cap is b_freq + 2 per beat
#const b_motive   = 6.
#const b_doctrine = 8.

% the stockpile levels the topical families read. The DOMAIN's thresholds
% are inlined by the topic (OutbreakTopic.DOCTRINE); these are the
% ENCODING's, and they are separate on purpose -- what an action needs on
% hand and what a story finds implausible are different questions.
#const thin_stockpile  = 2.   % at or below this, there is nothing to respond with
#const solid_stockpile = 5.   % at or above this, the country is not short

% how many beats of UNBROKEN community transmission before susceptible
% depletion is a reason for a wave to turn on its own. A beat is a week,
% and the recorded epidemic waves this stands in for run two to three
% months, so five weeks is the shortest interval over which "it ran out
% of people to reach" is a claim rather than an excuse. It was 2 in the
% first cut, which made depletion available in beat 3 of every telling
% and turned the free explanation into the default one.
#const burnout_window = 5.

% driver facts (present in a data-grounded task; absent in a bare
% standalone run, where every rule reading them just goes quiet)
#defined actionRate/2.        % the record's per-class rarity weight
#defined burdenWeight/2.      % the panel's epidemic burden score per country
#defined driftRate/2.         % the record's net transmission churn
#defined motive/3.            % directed end-state stakes
#defined focalCountry/1.      % a named protagonist  (task facts; absent,
#defined antagonistParty/1.   % named opposition      the burden-gated
#defined supportParty/1.      % named supporters      elections rule)

%% ========================================================================
#program base.

%% ---- principals & the core interface fills -----------------------------
% ALL THREE kinds are principals. The pathogen has to be an agent, not a
% state variable: the engine's opposition ticket (roles.lp) requires the
% antagonist to MOVE on the protagonist, and an epidemic curve cannot
% move on anybody.
country(C)     :- has(C, type("country")).
institution(I) :- has(I, type("institution")).
pathogen(P)    :- has(P, type("pathogen")).
agent(A) :- country(A).
agent(A) :- institution(A).
agent(A) :- pathogen(A).

% the signed intensity ladder. Only moves ON a counterpart get a rung:
% the standing measures are an authority acting on its own population, so
% they are neutral background here and the topic's own families price
% them instead.
ladderLevel("emerge",1).                ladderLevel("seed",1).
ladderLevel("screen_and_isolate",1).    ladderLevel("screen_arrivals",1).
ladderLevel("establish",2).             ladderLevel("resurge",2).
ladderLevel("suppress_transmission",2). ladderLevel("vaccinate",2).
ladderLevel("quarantine_arrivals",2).   ladderLevel("withhold_supplies",2).
ladderLevel("surge",3).                 ladderLevel("overwhelm_care",3).
ladderLevel("overwhelm_care_strained",3).
ladderLevel("contain_outbreak",3).      ladderLevel("seal_border",3).
ladderLevel("escape_immunity",4).       ladderLevel("certify_elimination",4).

actionIntensity(N,L) :- ladderLevel(N,L).
actionSign(N,pos)    :- ladderLevel(N,L), L >= 1.
actionSign(N,neg)    :- reliefClass(N).
actionSign(N,neg)    :- signalClass(N).

% capacity := the stockpile fluent (countermeasures + responders)
stockpile(C,X,0) :- numval(variable(("stockpile",C)), X, 0).
capacity(C,X,0)  :- stockpile(C,X,0).

% THE ENGINE'S kick_when_down IS STRUCTURALLY QUIET HERE, and that is a
% fact about this world rather than an omission. The charge fires when a
% grave move lands on a target whose capacity has reached the floor. Two
% things stop it. A pathogen has no self-interest to violate -- kicking a
% ruined country is what an epidemic DOES, and pricing it would price the
% disease for being a disease. And on the other side every threshold in
% OutbreakTopic.DOCTRINE exceeds the cost it guards, so no country's
% stockpile can reach the floor at all. Stated plainly, the way macrofin
% states that a funding market has no strangers: the topic's own
% `pile_on` charge (rational, below) carries the concern where it does
% apply, which is between states.

% a country's stockpile is ITS OWN resource -- so the causal chain does
% not let a country self-ground a beat by spending then re-reading its
% own supplies (the campaign/response/care gates all read it)
resourceOf(variable(("stockpile",C)), C) :- country(C).

% tie := any standing relation on the pair, either direction. The engine
% only ever asks "are these two strangers?" (bolt).
%
% `clear` is deliberately NOT a tie: a pathogen that has never reached a
% country IS a stranger to it, and an emergence with nothing behind it
% SHOULD read as a bolt from the blue. What keeps the ordinary
% importation from reading that way is the corridor -- see the rule
% below.
tieRel("imported").  tieRel("clusters").  tieRel("community").
tieRel("linked").    tieRel("partners").  tieRel("supplies").
tieRel("screening"). tieRel("restricted"). tieRel("sealed").
tieRel("mission").   tieRel("notified").  tieRel("pheic").
tie(S,T,0) :- holds2(F,S,T,0), tieRel(F).
tie(S,T,0) :- holds2(F,T,S,0), tieRel(F).

% ...and the pathogen is no stranger to a country one corridor away from
% an outbreak. This is what makes `bolt` discriminate rather than fire on
% every pathogen move: an importation down a live route from a country
% where the thing is established is the most ordinary event in the
% record, while the same arrival in a country with no such route is
% exactly the bolt the family exists to price.
% (written at 0 explicitly, not at `t`: this is #program base, where `t`
% is an ordinary constant rather than the step parameter, so a rule
% spelled with it grounds cleanly and fires never -- the exact silent
% failure Topic.check() cannot see, since every fluent name in it is
% real. The step(t) copies of these three rules are below.)
reachedAt(P,D,0) :- holds2("imported",P,D,0).
reachedAt(P,D,0) :- holds2("clusters",P,D,0).
reachedAt(P,D,0) :- holds2("community",P,D,0).
tie(P,C,0) :- pathogen(P), holds2("linked",C,D,0), reachedAt(P,D,0), C != D.
tie(C,P,0) :- tie(P,C,0), pathogen(P).

% the base case of the unbroken-wave recursion the driver menu reads
% (the recursive rule lives in step(t))
communitySince(C,0,0) :- holds2("community",_,C,0).

% stanceAt := the pair's rung on the TRANSMISSION ladder, as a number
% (higher = worse). WHO's own transmission classification. This powers
% the shape-of-change family (bad_faith, see_saw, drift_glut) in the
% engine -- which is exactly right here: an epidemic curve that steps
% down and back up inside a window is the signature of a story that does
% not hold together.
%
% FILLED IN BOTH DIRECTIONS, and the reason is worth stating. The engine
% canonicalizes an unordered pair with `S < T` (realism.lp's bad_faith
% and see_saw), so a ladder supplied in one direction only fires those
% two families precisely when the supplied direction happens to sort the
% right way. The pathogen's name is data -- `disease_x` here, `ebola` or
% `mpox` on a grounded board -- so a one-directional fill would make two
% families come and go with the alphabet. interface.lp calls stanceAt
% "the PAIR's position on the ladder", and a pair position is symmetric;
% filling it symmetrically is the faithful reading and it is also the
% robust one.
transmissionRank("clear",0).    transmissionRank("imported",1).
transmissionRank("clusters",2). transmissionRank("community",3).
stanceAt(P,C,R,0) :- holds2(F,P,C,0), transmissionRank(F,R).
stanceAt(C,P,R,0) :- stanceAt(P,C,R,0), pathogen(P).

% the border ladder is the topic's own -- ranked, but not the engine's
% stanceAt. One world, two ranked dyadic relations, and only one of them
% can be the engine's; the epidemic is the one the story is about, so the
% border ladder is read by this file's own families and its own feature
% axis instead.
borderRank("border_open",0). borderRank("screening",1).
borderRank("restricted",2).  borderRank("sealed",3).
borderAt(A,B,R,0) :- holds2(F,A,B,0), borderRank(F,R).

% pressureStanding := a standing coercive posture. The pathogen's is the
% transmission already under way; a country's is a border already shut
% against the counterpart, or an embargo in force. The ladder_jump
% template accepts either as prelude.
pressureStanding(P,C,0) :- holds2(F,P,C,0), transmissionRank(F,R), R >= 1.
pressureStanding(C,P,0) :- pressureStanding(P,C,0), pathogen(P).
pressureStanding(A,B,0) :- holds2(F,A,B,0), borderRank(F,R), R >= 2.
pressureStanding(A,B,0) :- holds2("embargo",A,B,0).

% schemas whose second argument is not the TARGET of the act. A
% determination under IHR Art. 12 is addressed to every State Party and
% the named country is its SUBJECT, not its target; the same goes for the
% temporary recommendations that follow. Without the exemption, WHO
% declaring an emergency reads as WHO moving against the country it is
% trying to help -- and, worse, qualifies WHO for the opposition ticket.
dyadExempt("declare_pheic"). dyadExempt("issue_recommendations").

%% ---- the registers -----------------------------------------------------
% aid: the classes that put countermeasures, people or forbearance back.
% These pay full freight at the conciliation gate.
aidClass("donate_countermeasures"). aidClass("deploy_team").
aidClass("deploy_mission").         aidClass("allocate_countermeasures").
aidClass("lift_embargo").

% the border's two directions of travel [OxCGRT C8]
borderTighten("screen_arrivals"). borderTighten("quarantine_arrivals").
borderTighten("seal_border").
borderEase("ease_arrivals"). borderEase("reopen_border").
borderEase("resume_travel").

% the pathogen's conciliatory register: the curve bending down. This is
% the topic's central implausibility and the whole reason the driver menu
% below exists.
curveClass("wane"). curveClass("recede").

reliefClass(N) :- aidClass(N).
reliefClass(N) :- borderEase(N).
reliefClass(N) :- curveClass(N).
% signal: cheaper conciliatory moves -- a state or the coordinator
% putting something on the record rather than anyone handing over stock.
signalClass("notify_who"). signalClass("declare_over").

% the response classes: what a state does TO the pathogen, as against
% what it does to its own population
responseClass("screen_and_isolate"). responseClass("suppress_transmission").
responseClass("contain_outbreak").   responseClass("vaccinate").
responseClass("certify_elimination").

% the standing measures, by PHSM family. Whipsaw is judged WITHIN a
% family: closing schools while reopening workplaces is a policy mix, not
% a reversal. [OxCGRT indicator in the comment.]
phsmFamily("close_schools",    schooling).  % C1
phsmFamily("reopen_schools",   schooling).
phsmFamily("close_workplaces", workplace).  % C2
phsmFamily("reopen_workplaces",workplace).
phsmFamily("ban_gatherings",   gathering).  % C3 + C4
phsmFamily("allow_gatherings", gathering).
phsmFamily("order_stay_at_home", movement). % C6
phsmFamily("lift_stay_at_home",  movement).
phsmFamily("mandate_masks",    masking).    % H6
phsmFamily("lift_masks",       masking).
phsmFamily("scale_testing",    surveillance).  % H2
phsmFamily("trace_contacts",   surveillance).  % H3
phsmFamily("stand_down_surveillance", surveillance).
phsmFamily("declare_emergency", emergency).
phsmFamily("end_emergency",     emergency).

phsmDirection("close_schools",    tighten). phsmDirection("reopen_schools",   loosen).
phsmDirection("close_workplaces", tighten). phsmDirection("reopen_workplaces",loosen).
phsmDirection("ban_gatherings",   tighten). phsmDirection("allow_gatherings", loosen).
phsmDirection("order_stay_at_home", tighten). phsmDirection("lift_stay_at_home", loosen).
phsmDirection("mandate_masks",    tighten). phsmDirection("lift_masks",       loosen).
phsmDirection("scale_testing",    tighten). phsmDirection("trace_contacts",   tighten).
phsmDirection("stand_down_surveillance", loosen).
phsmDirection("declare_emergency", tighten). phsmDirection("end_emergency",   loosen).

% the standing measures as fluents, for the stringency read-out
measureFluent("schools_closed").    measureFluent("workplaces_closed").
measureFluent("gatherings_banned"). measureFluent("stay_at_home").
measureFluent("masks_required").

capacityRung("capacity_ample"). capacityRung("capacity_strained").
capacityRung("capacity_overwhelmed").

%% ---- template fills the engine's generic families read ------------------
% the conciliation gate: which sign-neg classes are priced, and at what
% weight. The pathogen's own conciliation sits at the top of the range,
% because transmission falling for no reason is this topic's central
% implausibility -- the exact counterpart of macrofin's confidence
% returning for no reason. Handing over stock pays nearly as much; a
% signal is cheaper.
gateWeight("wane",5).                     gateWeight("recede",5).
gateWeight("donate_countermeasures",5).   gateWeight("deploy_team",5).
gateWeight("deploy_mission",5).           gateWeight("allocate_countermeasures",5).
gateWeight("lift_embargo",4).
gateWeight("ease_arrivals",4).            gateWeight("reopen_border",4).
gateWeight("resume_travel",4).
gateWeight("notify_who",3).               gateWeight("declare_over",3).

% dramaturgy exemptions. Allocation, hospital surge and bilateral
% consignments are genuinely repeatable -- a supply pipeline is a
% campaign, not an announcement.
sustainedClass("allocate_countermeasures"). sustainedClass("surge_hospitals").
sustainedClass("donate_countermeasures").
% ...and so is the wave mechanics, for a reason worth stating. `retold`
% exists to catch a telling that reruns a beat for effect. An epidemic
% that surges, falls back and surges again is not a rerun: multi-wave
% epidemics are the documented norm, not a dramatic device, and charging
% the second wave for resembling the first would price the record's own
% central pattern as a storytelling failure. The one-time transitions in
% a country's history -- the emergence, the establishment, the escape --
% stay chargeable, because those genuinely should not happen twice.
sustainedClass("surge"). sustainedClass("wane"). sustainedClass("recede").
% a corridor is opened and closed jointly and reads the same either way
symmetricClass("resume_travel"). symmetricClass("seal_border").

% base-rate rarity (novelty family). In a data-grounded run this comes
% from the record: OxCGRT indicator-transition counts for the response
% classes, WHO Disease Outbreak News frequencies for the pathogen's own.
% Unlisted classes pay the engine's default -- "forgot", never "free".
rarity(N,W) :- actionRate(N,W).

%% ---- the abduction menu (the mechanism is the engine's) ----------------
% the analyst may posit ONE unobservable premise. These are the things a
% case series and a policy tracker structurally cannot show: what is
% circulating where nobody is testing, what was promised off the record,
% and how much of the curve is the surveillance rather than the disease.
candidatePremise(unreported_transmission(C)) :- country(C).
candidatePremise(undetected_importation(C))  :- country(C).
candidatePremise(surveillance_gap(C))        :- country(C).
candidatePremise(private_assurance(A,C)) :- country(A), country(C), A != C.

%% ---- the budget pools ---------------------------------------------------
% each family -> its pool; the engine sums implausibility per pool and
% caps it. The engine's hoisted families join the topical family they
% share a concern with, so no story can buy an implausible rescue out of
% slack left in its repetition budget.
inPool(coher, p_coher).       inPool(contact, p_coher).
inPool(continuity, p_coher).
inPool(dynam, p_dynam).       inPool(pacing, p_dynam).
inPool(repetition, p_dynam).
inPool(rational, p_rational). inPool(selfinterest, p_rational).
inPool(novelty, p_freq).
inPool(motivation, p_motive).
inPool(doctrine, p_doctrine).

%% ---- roles: the protagonist (burden-gated election) --------------------
% whose outbreak this is. The record nominates on BURDEN -- incidence,
% growth and what the health system has left -- not on volume, so the
% biggest country on the panel does not win by construction. The gate is
% three-quarters of the maximum, the same reading macrofin arrived at for
% the same reason: burden is a level on a compressed scale, and a
% half-max gate nominates most of a panel during a pandemic.
protagonist(C) :- focalCountry(C).
topBurden(M)   :- M = #max{ N : burdenWeight(_,N) }.
focalNominee(C) :- burdenWeight(C,N), topBurden(M), 4*N >= 3*M, country(C).
namedFocal :- focalCountry(_).
someFocalNominee :- focalNominee(_).
1 { electedFocal(C) : focalNominee(C) } 1 :- not namedFocal, someFocalNominee.
protagonist(C) :- electedFocal(C).
:- focalCountry(C), not country(C).
#show focalCountry(@pddl(C)) : protagonist(C).

%% ---- roles: the antagonist ---------------------------------------------
% THE PATHOGEN DOES NOT STAND FOR ELECTION, and this is the one place
% this topic's role machinery departs from macrofin's. There, the funding
% market is a nominee like any other and wins because it is the only one
% that matters. Here, a board on which the pathogen can reach the
% protagonist -- it has arrived, or a live corridor connects the country
% to somewhere it has -- admits no telling in which it does nothing that
% is still an OUTBREAK scenario. So it takes the role by right, and the
% engine's opposition ticket (roles.lp) then forces at least one serious
% move on the protagonist, which is exactly the guarantee this topic
% needs and macrofin did not.
%
% Peers still stand, and they stand as an ELECTION on top: a country that
% SUPPLIES the protagonist without a standing partnership qualifies -- a
% supplier is not a friend, and whoever makes your tests can stop making
% them -- and so does one that has already shut its border. The choice is
% free rather than at-least-one, because the ticket is already punched;
% a second front has to earn its own clash.
antagonist(A) :- antagonistParty(A).
exposedTo(P,C) :- reachedAt(P,C,0).
exposedTo(P,C) :- country(C), holds2("linked",C,D,0), reachedAt(P,D,0), C != D.
antagonist(P) :- pathogen(P), protagonist(F), exposedTo(P,F), not namedAntagonist.
antagonistNominee(B) :- protagonist(F), country(B), B != F,
                        holds2("supplies",B,F,0), not holds2("partners",B,F,0).
antagonistNominee(B) :- protagonist(F), country(B), B != F,
                        borderAt(B,F,R,0), R >= 2.
namedAntagonist :- antagonistParty(_).
{ electedAntagonist(A) : antagonistNominee(A) } :- not namedAntagonist.
antagonist(A) :- electedAntagonist(A).
:- antagonistParty(_), not protagonist(_).
:- antagonistParty(C), protagonist(C).
#show antagonistParty(@pddl(A)) : antagonist(A).

%% ---- roles: the supporting cast (tie-gated election) -------------------
% who has skin in the game: a standing partnership, a supply relationship
% or a live corridor to the protagonist. The coordinator is always
% eligible -- that is what it is for. The pathogen never is.
supporter(A) :- supportParty(A).
supporterTie(B,F) :- holds2("partners",B,F,0).
supporterTie(B,F) :- holds2("partners",F,B,0).
supporterTie(B,F) :- holds2("supplies",B,F,0).
supporterTie(B,F) :- holds2("linked",B,F,0).
supporterNominee(B) :- protagonist(F), country(B), B != F, supporterTie(B,F),
                       not antagonist(B).
supporterNominee(I) :- protagonist(_), institution(I), not antagonist(I).
namedSupport :- supportParty(_).
{ electedSupporter(B) : supporterNominee(B) } :- not namedSupport.
supporter(B) :- electedSupporter(B).
:- supportParty(_), not protagonist(_).
:- supportParty(C), protagonist(C).
:- supporter(C), antagonist(C).
:- supporter(P), pathogen(P).
#show supportParty(@pddl(B)) : supporter(B).

#show drivenBy/2.

%% ========================================================================
#program step(t).

%% ---- interface fills at the beat's state -------------------------------
stockpile(C,X,t) :- numval(variable(("stockpile",C)), X, t).
capacity(C,X,t)  :- stockpile(C,X,t).
tie(S,T,t) :- holds2(F,S,T,t), tieRel(F).
tie(S,T,t) :- holds2(F,T,S,t), tieRel(F).
reachedAt(P,D,t) :- holds2("imported",P,D,t).
reachedAt(P,D,t) :- holds2("clusters",P,D,t).
reachedAt(P,D,t) :- holds2("community",P,D,t).
tie(P,C,t) :- pathogen(P), holds2("linked",C,D,t), reachedAt(P,D,t), C != D.
tie(C,P,t) :- tie(P,C,t), pathogen(P).
stanceAt(P,C,R,t) :- holds2(F,P,C,t), transmissionRank(F,R).
stanceAt(C,P,R,t) :- stanceAt(P,C,R,t), pathogen(P).
borderAt(A,B,R,t) :- holds2(F,A,B,t), borderRank(F,R).
pressureStanding(P,C,t) :- holds2(F,P,C,t), transmissionRank(F,R), R >= 1.
pressureStanding(C,P,t) :- pressureStanding(P,C,t), pathogen(P).
pressureStanding(A,B,t) :- holds2(F,A,B,t), borderRank(F,R), R >= 2.
pressureStanding(A,B,t) :- holds2("embargo",A,B,t).

% directed := the actor-on-actor projection. Every event2 and event3
% schema in this domain puts the actor first and the counterpart second
% (the third argument of `seed` is the SOURCE of the importation, of
% `declare_pheic` the pathogen), so one pair of rules covers the whole
% domain bar the two exempt classes.
dyad(N,S,T,t) :- event2(N,S,T,t), agent(S), agent(T), not dyadExempt(N).
dyad(N,S,T,t) :- event3(N,S,T,_,t), agent(S), agent(T), not dyadExempt(N).
directed(N,S,T,t) :- dyad(N,S,T,t).

% the beats, sorted by register, for everything below
escBeat(S,T,t)    :- dyad(N,S,T,t), ladderLevel(N,L), L >= 1.
aidBeat(S,T,t)    :- dyad(N,S,T,t), aidClass(N).
easeBeat(S,T,t)   :- dyad(N,S,T,t), borderEase(N).
signalBeat(S,T,t) :- dyad(N,S,T,t), signalClass(N).
% the pathogen's conciliation, split by which rung it bends. The split
% carries a real claim -- see the driver menu below.
waveBeat(S,T,t)  :- dyad("wane",S,T,t).
tailBeat(S,T,t)  :- dyad("recede",S,T,t).
curveBeat(S,T,t) :- waveBeat(S,T,t).
curveBeat(S,T,t) :- tailBeat(S,T,t).
concilBeat(S,T,t) :- aidBeat(S,T,t).
concilBeat(S,T,t) :- easeBeat(S,T,t).
concilBeat(S,T,t) :- curveBeat(S,T,t).
concilBeat(S,T,t) :- signalBeat(S,T,t).

% the country a beat is ABOUT, for the unary authority classes -- the
% standing measures have no counterpart, so the dyadic machinery cannot
% see them at all
authorityBeat(N,C,t) :- event1(N,C,t).

%% ================== conciliation: the driver menu =======================
% The engine's thaw_from_nowhere charges any conciliatory beat with no
% driven(S,T,t) behind it. WHAT COUNTS AS A REASON FOR AN EPIDEMIC CURVE
% TO BEND is irreducibly topical -- it is the substance of this topic and
% the largest single thing the engine could not supply -- so the whole
% menu lives here. Each driver also writes a drivenBy ledger entry, which
% is what later becomes the sentence's opening clause.

driven(S,T,t) :- concilBeat(S,T,t), outbreakDriver(S,T,t,_).
drivenBy(t,R) :- concilBeat(S,T,t), outbreakDriver(S,T,t,R).

% WHICH COUNTRY A CONCILIATORY BEAT CONCERNS. Either end of the pair can
% be the country whose condition supplies the reason: a peer reopening a
% border reads the other country's outbreak, and it also reads its own
% protection. Getting this wrong is not a missing driver, it is a whole
% missing HALF of the menu.
%
% But NOT every driver takes both ends, and this is where the topic
% departs from macrofin's single `concerns` relation. "Its measures are
% in force" is a reason for the curve to bend in the country that has
% them, and a reason to reopen a border TO that country -- it is not a
% reason for a country to reopen its OWN border, which is the opposite
% move to the one the measures are doing. So the epidemiological drivers
% below read `subject/4`, the beat's counterpart, and only the drivers
% that genuinely read either end use `concerns/4`.
concerns(S,T,t,T) :- concilBeat(S,T,t), country(T).
concerns(S,T,t,S) :- concilBeat(S,T,t), country(S).
subject(S,T,t,T)  :- concilBeat(S,T,t), country(T).

% AND ONE FURTHER SCOPE, because SUPPORT IS NOT SUPPRESSION. A deployed
% team, a consignment that landed and a determination on the record are
% how a response is RESOURCED; they are not, on their own, a reason for
% sustained community transmission to fall, because something still has
% to be done with them. The first cut of this menu let them drive
% anything, and the generator duly told a story in which a WHO mission
% arrived and the wave turned two beats later with no measure taken by
% anyone -- which reads as competence and is actually a missing step.
% So the logistics drivers reach every conciliatory beat EXCEPT the one
% that bends a wave.
%
% Find-test-trace-isolate is scoped the same way and for a published
% reason: contact tracing controls an outbreak at low case counts and
% loses the race at high ones (Hellewell et al. 2020), so it turns the
% clusters-to-sporadic tail and does not, by itself, turn a wave.
supported(S,T,t,C) :- subject(S,T,t,C), not waveBeat(S,T,t).

% --- the response is standing --------------------------------------------
% the heaviest measures in force: the curve bends because something is
% bending it. This is the driver the whole topic turns on, and it is the
% one the epidemiological literature is about. These four -- and only
% these four -- can turn a wave.
measuresAt(C,t) :- holds1("stay_at_home",C,t).
measuresAt(C,t) :- holds1("schools_closed",C,t), holds1("workplaces_closed",C,t).
distancingAt(C,t) :- holds1("gatherings_banned",C,t), holds1("masks_required",C,t).
surveillanceAt(C,t) :- holds1("testing",C,t), holds1("tracing",C,t).

outbreakDriver(S,T,t,measures_in_force(C)) :- subject(S,T,t,C),
    measuresAt(C,t-1).
outbreakDriver(S,T,t,distancing_in_force(C)) :- subject(S,T,t,C),
    distancingAt(C,t-1).
% find, test, trace, isolate: the response that does not need a lockdown,
% and cannot substitute for one
outbreakDriver(S,T,t,surveillance_in_force(C)) :- supported(S,T,t,C),
    surveillanceAt(C,t-1).
% a campaign that has actually run. Note the mark, not the beat: a
% campaign whose immunity the pathogen has since escaped is no longer a
% reason for anything, and `escape_immunity` clears exactly that mark.
outbreakDriver(S,T,t,population_vaccinated(C)) :- concerns(S,T,t,C),
    holds1("vaccinated",C,t-1).

% --- the epidemic's own arithmetic ---------------------------------------
% susceptible depletion: a wave that has run UNBROKEN for
% `burnout_window` beats turns because it is running out of people, and
% that is a reason with nothing to do with policy at all. It is the one
% driver on this menu that belongs to the disease rather than the
% response, and leaving it out would have made every plausible telling a
% story about government competence -- which is a thesis, not a model.
%
% "Unbroken" is carried by the recursion rather than by a pair of
% endpoints. Written as "community held at TT and holds at t" it would
% count a country that had a wave, contained it, and caught it again as
% having been in one continuously throughout -- crediting the depletion
% of the first wave to the second, which is the opposite of what the
% mechanism says.
communitySince(C,TT,t) :- communitySince(C,TT,t-1), holds2("community",_,C,t).
communitySince(C,t,t)  :- holds2("community",_,C,t).
outbreakDriver(S,T,t,susceptibles_depleted(C)) :- subject(S,T,t,C),
    communitySince(C,TT,t-1), t-1-TT >= burnout_window.
% ...and the immunity a previous wave left behind
outbreakDriver(S,T,t,prior_wave(C)) :- concerns(S,T,t,C),
    holds1("contained",C,t-1).

% --- somebody is on the ground -------------------------------------------
% the logistics half of the menu: resourcing, not suppression, so all
% three read `supported/4` and none of them turns a wave on its own.
%
% a deployed mission: the strongest reason on the menu that is not the
% country's own doing, and the one GOARN exists to produce
outbreakDriver(S,T,t,mission_deployed(I)) :- supported(S,T,t,C),
    holds2("mission",I,C,t-1), institution(I).
% a bilateral team already in country
outbreakDriver(S,T,t,team_on_the_ground(A)) :- supported(S,T,t,C),
    teamAt(A,C,TT), TT < t, A != C.
% a consignment already delivered
outbreakDriver(S,T,t,supplies_delivered(A)) :- supported(S,T,t,C),
    consignment(A,C,TT), TT < t, A != S.

% --- the emergency is on the record --------------------------------------
% a determination under IHR Art. 12 is a reason for anybody to send
% anything: it is the instrument that turns an outbreak into everyone's
% problem, which is what it was written to do.
outbreakDriver(S,T,t,emergency_declared(I,C)) :- aidBeat(S,T,t), subject(S,T,t,C),
    holds2("pheic",I,C,t-1).
outbreakDriver(S,T,t,recommendations_issued(I)) :- aidBeat(S,T,t), subject(S,T,t,C),
    holds2("recommendations",I,C,t-1).
% it was asked for: a mission goes where it was invited, and the reason a
% coordinator deploys is that a state party requested it. Without this
% the gate charged every deployment 5 for being unmotivated, which is the
% one aid class that is motivated by construction. (Nothing is let
% through: aid to a country at no risk at all is still coher's
% `unforced_relief`, at 8.)
outbreakDriver(S,T,t,asked_and_agreed(T)) :- aidBeat(S,T,t),
    event2("deploy_mission",S,T,t), holds2("assistance_requested",S,T,t-1).

% --- the donor's own borders ---------------------------------------------
% a country with a live corridor to an outbreak has a reason to help that
% needs no altruism: its own border. This is the self-interested half of
% contagion -- the same corridor that carries the pathogen is what
% motivates the consignment -- and it is read straight off the link
% graph, so on a grounded board it fires for exactly the neighbours the
% data says are next.
%
% Note what it does NOT license: a country with no corridor to the
% outbreak still finds nothing on the menu, and pays the gate. Being
% somebody's supplier is not, by itself, a reason to give them stock.
outbreakDriver(S,T,t,own_border(S,T)) :- aidBeat(S,T,t), country(S), country(T),
    holds2("linked",S,T,t-1), atRiskAt(T,t-1).

% --- the outbreak is itself the reason -----------------------------------
% a country with the thing loose in it does not need a further motive to
% put it on the record: the outbreak IS the motive, and this is the one
% driver that belongs to the conciliator rather than to its counterpart.
% Only the cheaper SIGNAL classes get it -- being in an outbreak is a
% reason to notify WHO, never a reason for somebody else to hand over
% stock, which is what unforced_relief exists to price.
outbreakDriver(S,T,t,outbreak_at_home(S)) :- signalBeat(S,T,t), country(S),
    atRiskAt(S,t-1).

% --- the far end turned ---------------------------------------------------
% the reasons a border reopens. All of them read the counterpart: what
% makes a corridor safe again is what happened at the other end of it.
outbreakDriver(S,T,t,outbreak_contained(C)) :- easeBeat(S,T,t), subject(S,T,t,C),
    holds1("contained",C,t-1).
outbreakDriver(S,T,t,transmission_ended(C)) :- easeBeat(S,T,t), subject(S,T,t,C),
    holds2("clear",_,C,t-1).
outbreakDriver(S,T,t,elimination_certified(C)) :- easeBeat(S,T,t), subject(S,T,t,C),
    holds1("eliminated",C,t-1).
% the country the pathogen came from put it out: the corridor this
% country closed was closed on somebody else's account, and that account
% is settled
outbreakDriver(S,T,t,source_contained(D)) :- easeBeat(S,T,t),
    importedFrom(_,S,D,TT), TT < t, holds1("contained",D,t-1).
% the coordinator stood the emergency down -- a reason that has nothing
% to do with T at all
outbreakDriver(S,T,t,emergency_over(I)) :- concilBeat(S,T,t),
    event2("declare_over",I,_,TT), TT < t, institution(I).

% --- the story's own thread ----------------------------------------------
% the same pair already stepped back once, and nothing since reopened the
% breach: a channel, once open, stays a reason
escBetween(S,T,TT,t) :- escBeat(S,T,TM), TM > TT, TM < t, concilBeat(S,T,TT).
outbreakDriver(S,T,t,own_thread(S,T)) :- concilBeat(S,T,t),
    concilBeat(S,T,TT), TT < t, not escBetween(S,T,TT,t).

% the bookkeeping the drivers above read
consignment(A,C,t) :- event2("donate_countermeasures",A,C,t).
teamAt(A,C,t)      :- event2("deploy_team",A,C,t).
importedFrom(P,C,D,t) :- event3("seed",P,C,D,t).
phsmTightenAt(C,F,t) :- phsmDirection(N,tighten), authorityBeat(N,C,t), phsmFamily(N,F).
phsmLoosenAt(C,F,t)  :- phsmDirection(N,loosen),  authorityBeat(N,C,t), phsmFamily(N,F).

% "at risk" -- the thing relief responds to. Wider than "has cases",
% because a country one corridor from an epidemic with nothing in the
% cupboard is exactly who a consignment is for.
atRiskAt(C,t) :- reachedAt(_,C,t).
atRiskAt(C,t) :- holds1("capacity_strained",C,t).
atRiskAt(C,t) :- holds1("capacity_overwhelmed",C,t).
atRiskAt(C,t) :- stockpile(C,X,t), X <= thin_stockpile.
atRiskAt(C,t) :- country(C), holds2("linked",C,D,t), reachedAt(_,D,t), C != D.

% the premise is a driver like any other (the engine owns the posit
% choice, the necessity minimize and the coverage floor)
premiseDriver(S,T,unreported_transmission(T),t) :- escBeat(S,T,t),
                                        posit(unreported_transmission(T)).
premiseDriver(S,T,undetected_importation(T),t) :- escBeat(S,T,t),
                                        posit(undetected_importation(T)).
premiseDriver(S,T,private_assurance(S,T),t) :- concilBeat(S,T,t),
                                        posit(private_assurance(S,T)).
% the darkest one on the menu: a curve that looks flat because nobody is
% looking at it is a reason to reopen a border, and it is a reason that
% is not true
premiseDriver(S,T,surveillance_gap(T),t) :- concilBeat(S,T,t),
                                        posit(surveillance_gap(T)).
driven(S,T,t) :- premiseDriver(S,T,_,t), concilBeat(S,T,t).
drivenBy(t,A)  :- premiseDriver(_,_,A,t).

% Reiter's justification: the telling must not rebut its own premise.
% If transmission went unreported, the country cannot have traced its way
% to containment without ever opening its eyes; if the importation went
% undetected, screening cannot have caught it; if the surveillance had a
% hole in it, the country cannot have been scaling testing at the time;
% and a country that privately promised another one supplies cannot then
% turn on it.
:- posit(unreported_transmission(C)), event2("contain_outbreak",C,_,_),
   not everTested(C).
:- posit(undetected_importation(C)), event2("screen_and_isolate",C,_,_).
:- posit(surveillance_gap(C)), event1("scale_testing",C,_).
:- posit(private_assurance(A,C)), escBeat(A,C,_).
everTested(C) :- event1("scale_testing",C,_).

%% ==================== coherence: the coher family =======================
% a move needs something to stand on.

% the heaviest measure on the scale, ordered in a country the pathogen
% has not reached and has no route to. Confining a population is not a
% precaution, it is a response, and where there is nothing to respond to
% there is nothing to stand on.
implausibility(coher, measure_without_cause(C), t, 6) :-
    event1("order_stay_at_home",C,t), not atRiskAt(C,t-1).

% stock handed to a country at no risk at all. This topic's version of
% capitulation: aid is a response to an outbreak, and where there is no
% outbreak and no route to one there is nothing to respond to.
implausibility(coher, unforced_relief(N,S,T), t, 8) :-
    dyad(N,S,T,t), aidClass(N), country(T), not atRiskAt(T,t-1).

% lifting a measure in the beat after transmission stepped UP. Doing the
% instrument backwards: the curve is the reason the measure exists.
implausibility(coher, easing_into_surge(C), t, 6) :-
    phsmLoosenAt(C,_,t), upshift(P,C,t-1), pathogen(P).

% a corridor reopened into a rising epidemic at the far end
implausibility(coher, reopening_into_surge(A,B), t, 5) :-
    easeBeat(A,B,t), upshift(P,B,t-1), pathogen(P), country(B).

% two countries sending each other consignments inside one window. That
% is not two acts of aid, it is a wash -- and it reads as one, which is
% why the repetition family cannot catch it: A supplying B and B
% supplying A are genuinely different acts, so `retold` is right to stay
% silent and something has to say that the PAIR is absurd.
implausibility(coher, circular_aid(A,C), t, 6) :-
    event2("donate_countermeasures",A,C,t), consignment(C,A,TT), TT < t.

%% ===================== dynamics: the dynam family =======================
% the sequence has to hold together.

% policy whipsaw: reversing a PHSM family inside two beats. The
% OxCGRT-shaped charge -- and the reason it is judged within a family is
% that closing schools while reopening workplaces is a policy mix, not a
% reversal.
implausibility(dynam, measure_whipsaw(C,F), t, 4) :-
    authorityBeat(N,C,t), phsmFamily(N,F), phsmDirection(N,D1),
    authorityBeat(N2,C,TT), phsmFamily(N2,F), phsmDirection(N2,D2),
    D1 != D2, TT >= t-2, TT < t.

% a border sealed and reopened inside the window. Border measures are
% expensive to impose and expensive to lift, and a country that does both
% inside three beats never meant either.
implausibility(dynam, sealed_then_open(A,B), t, 4) :-
    easeBeat(A,B,t), dyad(N,A,B,TT), borderTighten(N), TT >= t-2, TT < t.

% aid withdrawn almost as soon as it was given
implausibility(dynam, aid_reversed(S,T), t, 6) :-
    escBeat(S,T,t), ladderLevel(N,L), dyad(N,S,T,t), L >= 2,
    aidBeat(S,T,TT), TT >= t-3, TT < t.

% supplies stopped and released again inside the window. An export
% control is a decision taken at the top of a government and unwound the
% same way; a country that does both inside three beats never meant
% either, and the story is using the pair as scenery.
implausibility(dynam, embargo_flip(A,B), t, 5) :-
    event2("lift_embargo",A,B,t), event2("withhold_supplies",A,B,TT),
    TT >= t-2, TT < t.

% the emergency declared and stood down inside the window. Whatever the
% declaration was for, it was not for this.
implausibility(dynam, emergency_theatre(C), t, 5) :-
    event1("end_emergency",C,t), event1("declare_emergency",C,TT),
    TT >= t-2, TT < t.

%% =================== rationality: the rational family ==================
% actors act in their own interest.

% the empty cupboard giving to the full one: a country sending stock to
% one that has more of it than it does
implausibility(rational, upstream_donation(A,C), t, 7) :-
    event2("donate_countermeasures",A,C,t), stockpile(A,XA,t-1),
    stockpile(C,XC,t-1), XA <= XC.

% shutting the door on a country whose hospitals are already gone, or
% cutting off its supplies. This is where the engine's kick_when_down
% concern actually lives in this topic -- between states, where there is
% self-interest to violate -- and it is priced accordingly.
implausibility(rational, pile_on(A,B), t, 5) :-
    dyad(N,A,B,t), ladderLevel(N,L), L >= 2, country(A), country(B),
    holds1("capacity_overwhelmed",B,t-1).

% opening a corridor into sustained community transmission while your own
% country has none of it. The record can forgive a reopening to a country
% that contained the thing; it cannot forgive one to a country where it
% is still running.
implausibility(rational, reopen_into_epidemic(A,B), t, 6) :-
    easeBeat(A,B,t), holds2("community",P,B,t-1), pathogen(P),
    holds2("clear",P,A,t-1).

% closing borders while your own hospitals are overwhelmed and you have
% taken no measure at home. Every day spent on the frontier is a day not
% spent on the ward, and by this point the frontier is not where the
% disease is.
implausibility(rational, borders_over_care(C), t, 5) :-
    dyad(N,C,_,t), borderTighten(N), holds1("capacity_overwhelmed",C,t-1),
    not measuresAt(C,t-1).

% giving away the last of the cupboard while the thing is loose at home
implausibility(rational, give_away_the_last(C), t, 4) :-
    event2("donate_countermeasures",C,_,t), holds2("community",_,C,t-1).

% reopening the schools into an overwhelmed hospital system. It happens
% -- a country cannot keep them shut forever -- so this is priced, not
% forbidden, and priced low.
implausibility(rational, reopen_into_overwhelm(C), t, 3) :-
    event1("reopen_schools",C,t), holds1("capacity_overwhelmed",C,t-1).

%% ================ public-health doctrine: the doctrine family ===========
% Named rules about outbreaks and the law of them. There is no
% domain-independent analogue of any of these -- the engine cannot host
% them without pretending a generality it does not have -- so they stay
% topical, entire, with the citation in the comment. This is the direct
% counterpart of macrofin's macro-finance family and the CAMEO topic's
% IR-doctrine family.

% IHR (2005) Art. 43: additional health measures must not be "more
% restrictive of international traffic... than reasonably available
% alternatives", and must rest on scientific principles. A border sealed
% against a country with no local transmission at all is the canonical
% case, and it is the one the Emergency Committees keep naming.
implausibility(doctrine, article_43(A,B), t, 5) :-
    event2("seal_border",A,B,t), holds2("clear",P,B,t-1), pathogen(P).

% the barn door (Mateus et al. 2014; Errett, Sauer & Rutkow 2020): travel
% measures buy time before local transmission and buy nothing after it.
% Sealing the border when the thing is already established at home is the
% measure arriving one phase late.
implausibility(doctrine, barn_door(A,B), t, 4) :-
    dyad(N,A,B,t), borderTighten(N), holds2(F,_,A,t-1),
    transmissionRank(F,R), R >= 2.

% NOT charged, deliberately: a border measure during the containment
% phase, before local transmission. Restrictions imposed early DO delay
% importation (Chinazzi et al. 2020), so charging border measures as
% such would price a documented effect as a mistake. The charge above is
% conditioned on local transmission for exactly that reason, and the
% distinction is the whole content of the finding.

% surveillance first: you cannot control what you cannot see. Standing
% the testing down while the pathogen is still in the country is the
% response closing its eyes and calling it an outcome.
implausibility(doctrine, flying_blind(C), t, 4) :-
    event1("stand_down_surveillance",C,t), reachedAt(_,C,t-1).

% IHR (2005) Art. 6: a State Party shall notify WHO within 24 hours of
% assessing an event that may constitute a public health emergency of
% international concern. Judged at the horizon, because silence is only
% silence once the window has closed -- see check(t) below.

% equitable allocation (the WHO framework, and the export controls of
% 2021): withholding countermeasures from a country in an epidemic while
% your own has none of it. The supplier's leverage is at its greatest
% exactly when its use is least defensible.
implausibility(doctrine, hoarding(A,B), t, 5) :-
    event2("withhold_supplies",A,B,t), holds2(F,P,B,t-1),
    transmissionRank(F,R), R >= 2, holds2("clear",P,A,t-1).

% the prevention paradox (Rose 1981): a measure that works removes the
% evidence that it was needed. Lifting the heaviest measures in the beat
% right after transmission fell, and before the outbreak was contained,
% is the paradox in its operational form -- and it is how second waves
% are made.
implausibility(doctrine, prevention_paradox(C), t, 4) :-
    phsmLoosenAt(C,F,t), F != emergency, downshift(P,C,TT), pathogen(P),
    TT >= t-2, TT < t, not holds1("contained",C,t-1).

%% ========================================================================
#program check(t).

%% ---- the budget pools (the engine caps each; freq scales with t) -------
poolCap(p_coher,    b_coher,      t) :- query(t).
poolCap(p_dynam,    b_dynam,      t) :- query(t).
poolCap(p_rational, b_rational,   t) :- query(t).
poolCap(p_freq,     b_freq + 2*t, t) :- query(t).
poolCap(p_motive,   b_motive,     t) :- query(t).
poolCap(p_doctrine, b_doctrine,   t) :- query(t).

%% ---- doctrine judged at the horizon ------------------------------------
% IHR Art. 6, the notification duty. The clock is 24 hours from
% assessment; a window that closes with community transmission established
% and WHO never told is the treaty's central failure mode, and the reason
% the 2005 revision exists at all.
notifiedEver(C) :- query(t), event2("notify_who",C,_,_).
notifiedEver(C) :- query(t), holds2("notified",_,C,0).
implausibility(doctrine, ihr_silence(C), t, 6) :-
    query(t), holds2("community",_,C,t), country(C), not notifiedEver(C).

%% ---- dynam charges judged at the horizon -------------------------------
% a move nobody ever answered. One side simply acting on the other is not
% a story -- and in this topic it is also not an outbreak, since an
% epidemic that meets no response at all is a different object from the
% one the record contains.
answeredMove(S,T,TT) :- query(t), escBeat(S,T,TT), dyad(_,T,S,TM), TM > TT.
answeredMove(S,T,TT) :- query(t), escBeat(S,T,TT), country(T),
                        authorityBeat(_,T,TM), TM > TT.
implausibility(dynam, dangling(S,T), TT, 5) :-
    query(t), escBeat(S,T,TT), agent(S), country(T),
    not answeredMove(S,T,TT).

% the window closes with the population still confined and the pathogen
% gone. A stay-at-home order is a measure, not a settlement; a story that
% leaves one standing over a contained outbreak has not finished.
implausibility(dynam, still_confined(C), t, 3) :-
    query(t), holds1("stay_at_home",C,t), holds1("contained",C,t).

%% ---- coher charge judged at the horizon --------------------------------
% the outbreak never answered at all: the window closes with community
% transmission and the authority never did one thing about it
respondedTo(C) :- query(t), responseClass(N), event2(N,C,_,_).
respondedTo(C) :- query(t), phsmTightenAt(C,_,_).
respondedTo(C) :- query(t), holds2("mission",_,C,t).
implausibility(coher, outbreak_ignored(C), t, 5) :-
    query(t), holds2("community",_,C,t), country(C), not respondedTo(C).

%% ---- the supporting cast's ticket and bid ------------------------------
% an elected supporter must actually help: a supporter that never moves
% for the protagonist is not a supporter, and the telling is infeasible.
helped(B,F) :- query(t), aidBeat(B,F,_).
helped(B,F) :- query(t), easeBeat(B,F,_).
helped(B,F) :- query(t), event2("deploy_mission",B,F,_).
:- query(t), supporter(B), protagonist(F), not helped(B,F).
% ...and a supporter that moves seriously AGAINST the protagonist is not
% a supporter either
:- query(t), supporter(B), protagonist(F), escBeat(B,F,_).
#maximize { 3@3,B : supporter(B), protagonist(F), helped(B,F) }.

% the opposition ticket, qualified: a border measure the mover reversed
% within two beats is scripted opposition, not the real thing. The engine
% derives roleClash and asks the topic which ones do not count.
dismissedClash(A,TT) :- roleClash(A,TT), dyad(N,A,F,TT), borderTighten(N),
                        protagonist(F), easeBeat(A,F,TM), TM > TT, TM <= TT+2.

%% ---- diversity features: the topic's tonal axes ------------------------
% Pure read-out. Each axis is classified FREE (the objective stack is
% indifferent to it above the @-1 tiebreak) / CONTESTED (a story tier has
% a real preference), the same discipline features.lp uses.
featureAxis(closure_beats; easing_beats; net_transmission_drift;
            opening_transmission; terminal_transmission).

beatDirection(TT,tighten) :- phsmTightenAt(_,_,TT).
beatDirection(TT,loosen)  :- phsmLoosenAt(_,_,TT).

% [FREE] how much of the telling is the authority closing things down
feature(closure_beats, N) :- query(t), N = #count{ TT : beatDirection(TT,tighten) }.
% [FREE] ...and opening them again
feature(easing_beats, N)  :- query(t), N = #count{ TT : beatDirection(TT,loosen) }.

% [CONTESTED @1] where the epidemic ended up, netted over the board.
% Counted on the canonical direction only: stanceAt is filled both ways
% (see base), so counting shifts blind to direction would double every
% one of them.
feature(net_transmission_drift, V) :- query(t),
    U = #count{ C,TT : upshift(P,C,TT),   pathogen(P), country(C) },
    D = #count{ C,TT : downshift(P,C,TT), pathogen(P), country(C) }, V = U - D.

% [FREE] the transmission classification the window opened and closed on
feature(opening_transmission, R)  :- query(t), protagonist(F),
                                     transmissionRank(R,_), holds2(R,_,F,0).
feature(terminal_transmission, R) :- query(t), protagonist(F),
                                     transmissionRank(R,_), holds2(R,_,F,t).

%% ---- diversity features: the analyst axes ------------------------------
% The four questions an analyst actually asks of an outbreak scenario,
% each mapping onto a named question in the response literature. The
% values NAME their participants, so the difference table stays readable
% even when the roles vary between tellings.
featureAxis(containment_mode; support_source; spread_reach;
            terminal_stringency).

% [CONTESTED @2] HOW it closed. Ranked by what the containment COST, not
% by when it happened: a country that locks down and then sees the market
% for its exports reopen closed by locking down, and everything after is
% consequence. Ranking by recency instead -- the obvious first cut --
% reports "the curve turned" for nearly every telling and hides the
% lockdown, the campaign and the border closure that actually did the
% work. The axis exists to tell an analyst how a scenario ended; an axis
% that answers "transmission fell" for every path answers nothing.
containmentRank(elimination(F),    7) :- protagonist(F).
containmentRank(lockdown(F),       6) :- protagonist(F).
containmentRank(vaccination(F),    5) :- protagonist(F).
containmentRank(border_closure(F), 4) :- protagonist(F).
containmentRank(find_and_trace(F), 3) :- protagonist(F).
containmentRank(who_mission(I,F),  2) :- protagonist(F), institution(I).
containmentRank(natural_waning(F), 1) :- protagonist(F).

containmentAt(elimination(F)) :- query(t), protagonist(F),
    event2("certify_elimination",F,_,_).
containmentAt(lockdown(F)) :- query(t), protagonist(F),
    event2("suppress_transmission",F,_,_).
containmentAt(vaccination(F)) :- query(t), protagonist(F),
    event2("vaccinate",F,_,_).
containmentAt(border_closure(F)) :- query(t), protagonist(F),
    dyad(N,F,_,_), borderTighten(N).
containmentAt(find_and_trace(F)) :- query(t), protagonist(F),
    event2("contain_outbreak",F,_,_).
containmentAt(who_mission(I,F)) :- query(t), protagonist(F),
    event2("deploy_mission",I,F,_).
containmentAt(natural_waning(F)) :- query(t), protagonist(F),
    curveBeat(_,F,_).

costlierContainment(R) :- containmentAt(R), containmentAt(R2),
                          containmentRank(R,K), containmentRank(R2,K2), K2 > K.
feature(containment_mode, M)    :- query(t), containmentAt(M),
                                   not costlierContainment(M).
feature(containment_mode, none) :- query(t), protagonist(_), not containmentAt(_).

% [CONTESTED @2] who stood behind it, and how far away they were: none <
% domestic < bilateral < mission < allocation is NOT a ranking of
% generosity but of how far outside the country the help came from
supportAt(1,domestic(F),TT) :- query(t), protagonist(F),
    event1("surge_hospitals",F,TT).
supportAt(2,bilateral(A,F),TT) :- query(t), protagonist(F),
    event2("donate_countermeasures",A,F,TT).
supportAt(2,bilateral(A,F),TT) :- query(t), protagonist(F),
    event2("deploy_team",A,F,TT).
supportAt(3,mission(I,F),TT) :- query(t), protagonist(F),
    event2("deploy_mission",I,F,TT).
supportAt(4,allocation(I,F),TT) :- query(t), protagonist(F),
    event2("allocate_countermeasures",I,F,TT).
deeperSupport(D)  :- supportAt(D,_,_), supportAt(D2,_,_), D2 > D.
deepestSupport(D) :- supportAt(D,_,_), not deeperSupport(D).
feature(support_source, V)    :- query(t), deepestSupport(D), supportAt(D,V,_).
feature(support_source, none) :- query(t), protagonist(_), not deepestSupport(_).

% [FREE] how far the thing travelled: distinct countries it arrived in
% during the window
feature(spread_reach, N) :- query(t),
    N = #count{ C : importedFrom(_,C,_,_) }.

% [CONTESTED @1] what the protagonist is still living under at the close.
% This is OxCGRT's Stringency Index in miniature -- a count of standing
% measures, banded -- and it is the axis an analyst reads first, because
% two scenarios that end with the same case count and different
% stringency are two different futures.
standingMeasures(N) :- query(t), protagonist(F),
    N = #count{ M : measureFluent(M), holds1(M,F,t) }.
stringencyBand(none)     :- standingMeasures(0).
stringencyBand(light)    :- standingMeasures(N), N >= 1, N <= 2.
stringencyBand(moderate) :- standingMeasures(N), N >= 3, N <= 4.
stringencyBand(severe)   :- standingMeasures(N), N >= 5.
feature(terminal_stringency, B) :- query(t), stringencyBand(B).
