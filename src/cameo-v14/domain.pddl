;; cameo-toy v14: simplified geopolitical event domain loosely based on the
;; CAMEO event ontology (Conflict and Mediation Event Observations),
;; the coding scheme used for news-derived event data (e.g. GDELT/ICEWS).
;; Each action is tagged with the CAMEO top-level category it abstracts.
;;
;; Changes from v13: STAKES AND CONSEQUENCES. Wars gain something to
;; win, reforms gain a way back, and four consistency gaps found in
;; real runs close:
;;   - occupy ?s ?t ?p (CAMEO 192): wars get STAKES — the one new
;;     predicate, (occupies ?s ?t), directed and reportable like
;;     sanctions/aid/mobilized. Seizure when the defense collapses:
;;     in-conflict, the front mobilized, a shared border, and the
;;     defender's war chest empty (economy <= 0, surrender's gate).
;;     Occupation radicalizes the occupied public (discontent). The
;;     fluent starts false everywhere, so problem files and the
;;     grounder parse unchanged.
;;   - withdraw ?s ?t (CAMEO 0874): the material concession — return
;;     the seized ground once the shooting has stopped (not
;;     in-conflict: withdrawal under fire would be retreat, a
;;     different event this fragment does not tell). Gives
;;     de-escalation something real to trade and resolution futures
;;     their landmark.
;;   - backslide ?g ?p (CAMEO 172): reforms can be UNDONE — the
;;     rolled-back-reforms report line becomes reachable, and with
;;     reward-reform the relief scam is tellable: reform, collect the
;;     relief, renege (the reneging re-sows discontent).
;;   - lift-sanctions / reward-reform gain the target's population
;;     parameter and clear its discontent: relief calms the street
;;     the package radicalized — before v14 the grievance outlived
;;     its cause forever. (An approximation: one relief clears the
;;     discontent whatever mix of causes sowed it.)
;;   - impose-sanctions' regime now BLOCKS forge-ties/provide-aid in
;;     either direction: v13 could open trade ties across a standing
;;     sanctions regime once the dyad cooled to neutral (seen in a
;;     real run: "Poland-Russia forge trade ties" under sanctions).
;;     Relief first, ties second.
;;   - attack/strike/join-war now SEVER (allied ...) like they sever
;;     (partners ...): v13 allowed "allied and at war" — war ends the
;;     treaty without waiting for a renunciation beat.
;; v13 remains frozen as the previous reference model.
;;
;; Changes from v12: CLOSING THE LOOPS. v12 could still start things it
;; could not answer or end: a war drew no reaction from anyone but
;; allies, a beaten side with no mediator and a quiet public was stuck
;; at war forever, an uprising could only end in collapse, repression
;; and aid were ratchets with no explicit relief, wartime talks could
;; not fail, and (reformed ?g) was write-only — the sanctions-for-
;; reform arc had no payoff event. Seven actions close the loops — no
;; new predicates, so problem files and the GDELT grounder's output
;; parse unchanged:
;;   - condemn-aggression ?x ?s ?t (CAMEO 11): bystander response — a
;;     third country neutral with a warring party turns tense with it.
;;     The road into the "world sanctions the invader" coalition story
;;     for non-allied status-quo powers (condemn-aggression ->
;;     threaten -> impose-sanctions), which v12 could only tell for
;;     treaty allies (back-ally) or in answer to repression (condemn).
;;   - surrender ?s ?t (CAMEO 0873): the military war terminal — a
;;     warring side whose war chest is empty (economy <= 0, read:
;;     collapse) capitulates unilaterally: the war steps down to
;;     hostile and the loser's front stands down. Ceasefire needs
;;     talks, yield-to-pressure needs protests; a crushed country with
;;     neither now has an exit. The stood-down front leaves the loser
;;     exposed to the deterrence gate's surprise-attack branch —
;;     pricing, not mechanics, keeps the victor's peace.
;;   - reject-mediation ?s ?t (CAMEO 125): wartime talks can FAIL —
;;     either belligerent walks out of mediated talks, cutting the
;;     channels mid-war. expel-diplomats stops at hostile, so in v12,
;;     once mediate-conflict opened talks, ceasefire stayed on the
;;     table forever.
;;   - crush-uprising ?g ?p (CAMEO 175): the state wins — the uprising
;;     is put down by force, back under standing repression, at a
;;     point of economy; the grievance (discontent) survives. v12's
;;     uprising had exactly one exit: government-falls.
;;   - ease-repression ?g ?p (CAMEO 081): explicit relief on the
;;     domestic ratchet — a government not currently facing the street
;;     lifts its repression (the domestic lift-sanctions: v12's
;;     (repressed ...) cleared only when the government fell).
;;   - cut-aid ?s ?t (CAMEO 162): the aid tap gets a shutoff — a
;;     patron cuts off a client once the dyad sours (tense or worse).
;;     The (aid ...) tie was permanent in v12.
;;   - reward-reform ?s ?t (CAMEO 0841): the payoff event — the
;;     imposer lifts sanctions on a target that REFORMED, even under
;;     standing hostility (lift-sanctions' complement by the action-
;;     split idiom: below hostility the plain relief applies, at
;;     hostile-or-worse only reform buys it). The first reader of
;;     (reformed ?g): the sanctions -> unrest -> collapse -> relief
;;     arc completes.
;; v12 remains frozen as the previous reference model.
;;
;; Changes from v11: DOMESTIC DEPTH. The domestic strand stops being a
;; cul-de-sac — the street reaches back into the security track, and
;; unrest gets a terminal:
;;   - yield-to-pressure ?g ?t ?p (CAMEO 08): the street ends wars —
;;     a government at war, facing protests at home, takes the
;;     ceasefire BECAUSE of the pressure. Unlike ceasefire it needs no
;;     open channels: capitulation to the street is unilateral. The
;;     war -> discontent -> protest -> yield arc — the classic
;;     war-termination story — becomes tellable.
;;   - rise-up ?p ?g (CAMEO 14): a crackdown that fails radicalizes —
;;     protest under standing repression boils over into (uprising);
;;     the point of no return on the domestic ladder.
;;   - government-falls ?g ?p (CAMEO 14): the uprising resolves in
;;     collapse — a new leadership reforms, the unrest clears, the
;;     turmoil costs a point of economy. Sanctions-strangle strategies
;;     get their real-world terminal.
;; The domestic states also join the end-of-story report (encoding
;; side): protests gripping or subsiding, repression, uprisings and
;; reforms show up in "What changed" per country. v11 remains frozen
;; as the previous reference model.
;;
;; Changes from v10: DYNAMIC ALLIANCES. (allied ?a ?b) leaves the
;; static-trait block: alliances form, break and flip in-story, with
;; the two classic realignment behaviours from IR theory as actions:
;;   - form-alliance ?a ?b ?c (CAMEO 057): BALANCING — two countries
;;     on workable terms (security-neutral or trading partners) align
;;     against a shared threat ?c both are hostile-or-worse with. The
;;     threat parameter is the cause: alliances are not forged in a
;;     vacuum.
;;   - defect-to ?a ?b ?c (CAMEO 16): BANDWAGONING — ?a abandons its
;;     alliance with ?b for a clearly stronger patron ?c it already
;;     trades with (partners, security-neutral, economy above the old
;;     ally's): defection follows the money.
;;   - renounce-alliance ?a ?b (CAMEO 16): an alliance does not
;;     survive a live dispute — either member can formally end it
;;     once the dyad is tense or worse.
;; back-ally/join-war/arm-ally read (allied ...) unchanged, so an
;; alliance formed mid-story licenses a war entry later — and allied
;; joins the report vocabulary (symTie in the encoding): alliances
;; formed and broken show up in "What changed". Problem files and the
;; grounder are unchanged — the curated table simply becomes the
;; opening state. v10 remains frozen as the previous reference model.
;;
;; Changes from v9: DIRECTED MOBILIZATION. (mobilized ?a) becomes
;; (mobilized ?a ?t) — forces massed AGAINST someone, per front:
;;   - a country can mobilize on several fronts (one beat and one
;;     economy point each: every front is an army group), and stand
;;     each down separately (demobilize ?a ?t);
;;   - attack/strike/offensive need forces pointed at THE target —
;;     and the deterrence gate reads (mobilized ?t ?s): a defender
;;     deters only on fronts it actually covers, so a surprise attack
;;     is an attack where the forces are not;
;;   - join-war needs the ally mobilized against the aggressor
;;     specifically, which arm-ally now sets up: the patron's arms
;;     point at the adversary they were sent for;
;;   - provide-aid splits (the standing action-split idiom): the
;;     opening transfer keeps the name, wartime patronage becomes
;;     sustain-ally ?s ?t ?adv, gated on the receiver's front;
;;   - recover loses its guns-vs-butter gate — "not mobilized against
;;     ANYONE" is a universal this fragment cannot say (the standing
;;     mechanics-vs-pricing idiom: rebuilding while forces are massed
;;     is legal and priced, and the narrative repetition cap already
;;     reins in recover spam);
;;   - mobilization becomes a REPORTABLE directed tie: forces massed
;;     and stood down show up in the end-of-story relation report
;;     like sanctions and aid do;
;;   - skirmish now sows discontent in the target's population —
;;     border clashes radicalize publics, so an incident has causal
;;     children (protest, crackdown, diversion, condemnation) instead
;;     of being narratively terminal.
;; The domain name stays cameo-toy; v9 remains frozen as the previous
;; reference model. NOTE: problem files must now write (mobilized a b)
;; per front — the GDELT grounder does this per in-conflict dyad.
;;
;; Changes from v8: the INCIDENT TIER. v8 had no texture between
;; "hostile" and open war: nothing could clash, signal, or arm below
;; the attack threshold, so every story either stayed diplomatic or
;; went all the way. Three actions fill the gap:
;;   - skirmish (CAMEO 19): a limited clash between hostile neighbors
;;     — war-like texture WITHOUT war: the ladder stays hostile, the
;;     target pays a point of economy. Sub-threshold violence needs
;;     no mobilization and no deterrence margin, which is the point.
;;   - expel-diplomats (CAMEO 16): cut the channels WITHOUT climbing
;;     the ladder — threaten cuts talks by escalating, expulsion cuts
;;     them in place: displeasure signalled, level kept.
;;   - arm-ally (CAMEO 07): a patron puts a threatened ally on a war
;;     footing at the patron's expense — the client gets (mobilized)
;;     without paying mobilize's cost, so deterrence can be bought
;;     for an ally (and join-war's mobilization gate can be opened by
;;     a patron). Requires the alliance and a hostile-or-worse
;;     adversary to arm against.
;; The domain name stays cameo-toy: problem files (and the GDELT
;; grounder's output) parse unchanged — v9 only adds actions. v8
;; remains frozen as the previous reference model.
;;
;; Changes from v7: the DE-ESCALATION PACKAGE. v7 could start things it
;; could not end — three ratchets that biased every long horizon toward
;; permanent militarization:
;;   - mobilization was irreversible: nothing deleted (mobilized ?a), so
;;     no resolution future could tell the stand-down story;
;;   - the world economy only shrank: aid transfers, everything else
;;     decreases — "calm" was merely less destruction, never rebuilding;
;;   - sanctions outlived their cause: the only relief was a side effect
;;     of deescalate, yielder-side.
;; Three actions close the loops:
;;   - demobilize (CAMEO 0872): stand down from the war footing.
;;     Deliberately PERMISSIVE mechanics — this PDDL fragment cannot say
;;     "at war with nobody" (no universal preconditions), so the ASP
;;     plausibility layer prices demobilizing mid-war instead of the
;;     domain forbidding it (the standing mechanics-vs-pricing idiom).
;;     Standing down exposes you: the surprise-attack branch of the
;;     deterrence gate applies to the newly unmobilized.
;;   - recover (CAMEO 06-flavored): peacetime rebuilding, +1 economy per
;;     beat. Gated on NOT mobilized (guns vs butter, the converse of
;;     mobilize's cost); rebuilding while a war still rages (attacked
;;     but never mobilized) is legal and priced, not forbidden.
;;   - lift-sanctions (CAMEO 0841): explicit relief, imposer-side, once
;;     the dyad is below hostile — gives resolution futures their
;;     landmark event instead of sanctions persisting forever.
;; The domain name stays cameo-toy: v7 problem files (and the GDELT
;; grounder's output) parse unchanged against v8 — v8 only adds actions.
;; v7 remains frozen as the previous reference model.
;;
;; Changes from v6: DEPENDENCE ASYMMETRY on the economic track. The
;; partners tie stays boolean and symmetric, but a curated static trait,
;; (dependent ?a ?b) — "?a's economy leans on ?b", strictly one direction
;; per pair, recorded only where the asymmetry is stark — prices WHO NEEDS
;; WHOM MORE into the event that severs the tie:
;;   - sanction-dependent: cutting off a partner that depends on you is
;;     leverage — the dependent loses 2, the imposer 1: a dominant partner
;;     can strangle a dependent minnow below the war floors alone, no
;;     coalition needed;
;;   - sanction-supplier: sanctioning the partner YOU depend on is
;;     self-harm at a premium — the imposer loses 2, the target 1;
;;   - plain impose-sanctions keeps the symmetric -1/-1 price but no
;;     longer applies to a dependence-marked partner dyad: where the
;;     asymmetry is on record the cost profile is FORCED, not optional
;;     (the encoding has no conditional effects, so price discrimination
;;     is action-split, like mediate/mediate-conflict);
;;   - the premium prices the SEVERING only — both variants require a
;;     standing (partners ...) tie, so follow-up packages on an already
;;     severed dyad fall back to the plain action, consistent with
;;     standing regimes being priced into the grounded economies;
;;   - entangled peers (stark dependence both ways, e.g. USA-CHN) get no
;;     dependent entry by curation — mutual dependence is not asymmetry —
;;     so decoupling them stays symmetric pain.
;; Being static, (dependent ...) never enters the behaviour signature: it
;; sharpens costs without multiplying behaviour classes.
;;
;; Also in v7: SANCTION CAPACITY. Sanctions used to be the one power tool
;; every country wielded equally — any hostile minnow could shave a
;; superpower point-for-point. A fresh package now needs the weight to
;; squeeze, (> (+ (economy ?s) 2) (economy ?t)), OR a standing package
;; from the target to answer, (sanctions ?t ?s): initiation is
;; weight-gated, retaliation is free (counter-sanctions from below are
;; real answered behaviour — Russia's 2014 counter-embargo on a far
;; larger EU). Near-peers clear the margin, so coalition strangling
;; still works. The dependence variants are exempt: sanction-dependent's
;; leverage is the tie, not raw size, and sanction-supplier is self-harm,
;; which needs no licence.
;;
;; Changes from v5: TWO-TRACK RELATIONS. The security ladder loses its
;; odd one out — `cooperative` (only reachable via aid, never left) — and
;; the economic dimension becomes an ORTHOGONAL symmetric tie,
;; (partners ?a ?b). Any combination is legal: tense + partners is the
;; US-China shape a single ladder cannot express. Cross-track couplings:
;;   - provide-aid establishes partners; forge-ties (new, CAMEO 06) lets
;;     two neutral countries partner up without a patronage gradient;
;;   - impose-sanctions SEVERS partners — decoupling is an explicit event
;;     with a lasting mark in the end state;
;;   - attack/strike/join-war sever partners — war scars trade;
;;   - mediation brokers are neutral-or-partners with both sides;
;;   - demand keys on the security ladder only, so a revisionist CAN
;;     pressure its own trade partner (v5's cooperative blocked it).
;;
;; Changes from v4: COSTS AND DETERRENCE via one numeric fluent,
;; (economy ?c) — a national capacity pool:
;;   - mobilizing needs economy >= 2 and costs 1 (guns vs butter: a
;;     mobilized posture deters but drains);
;;   - deterrence: attacking a MOBILIZED defender requires a clear margin
;;     — (> (economy ?s) (+ (economy ?t) 1)): a mobilized defender fights
;;     at a premium, and since mobilizing itself costs 1, arming can never
;;     make a peer MORE attackable than staying unarmed; unmobilized
;;     targets can be surprise-attacked by anyone meeting the war floor;
;;   - war attrition: attack/strike drain both sides; the new `offensive`
;;     action grinds economies and sows war-weariness, so wars burn out —
;;     once the floor is unaffordable only mediation and ceasefire remain:
;;     "who blinks first" becomes a matter of reachability;
;;   - sanction pain: a fresh package costs both sides 1 (the imposer pays
;;     in trade) — standing regimes are already priced into the grounded
;;     economies, so a package shaves rather than halves; strangling a
;;     rival below the war floors takes a coalition, or a minnow target;
;;   - aid transfers 1 economy point: patrons can prop up an ally — the
;;     first transfer opens the relationship, and the tap stays open only
;;     while the receiver is mobilized (sustained wartime patronage).
;; Economies may go negative under sustained offensives (read: collapse).
;;
;; Carried over from v4, in order of realism impact:
;;   1. Relations are SYMMETRIC BY INVARIANT: every action updates both
;;      directions of a dyad, and problems must initialise both directions
;;      to the same level. War, threats and detentes are mutual; the
;;      parameter order (?s ?t) still records who initiated the event.
;;      Preconditions read one direction only — the invariant covers the
;;      other. This matches the behaviour space, which tracks one direction
;;      per pair (combinations) by design.
;;   2. Countries are HETEROGENEOUS via static traits: (major-power ?c)
;;      grants long-range strike reach, (adjacent ?a ?b) gates ground
;;      attack, (allied ?a ?b) lets a country side with a warring ally
;;      (back-ally) and enter the war itself (join-war), (revisionist ?c)
;;      gates who initiates disputes from neutral.
;;      Status-quo countries still escalate — but only in response
;;      (condemn, back-ally, divert) or once a dyad is already tense.
;;   3. Strands INTERACT: sanctions, invasion and sustained offensives sow
;;      discontent in the target's population; a leader facing protests can
;;      start a foreign dispute to rally the public (diversionary
;;      escalation).
;;
;; Security ladder per dyad (exactly one level holds):
;;   neutral <-> tense <-> hostile <-> in-conflict
;; (de-escalation steps require open talks; talks under hostility or
;; open conflict come from third-party mediation; open war cuts talks;
;; de-escalation is always FREE — the exhausted party can always blink)
;; Orthogonal economic tie per dyad: (partners ?a ?b), symmetric.
;;
;; Problem conventions:
;;   - initialise every dyad's security level in BOTH directions, equal
;;   - write (adjacent ...), (allied ...) and (partners ...) both ways
;;   - write (dependent ...) ONE way only, at most one direction per pair
;;     — it records who needs whom MORE, not trade volume
;;   - (occupies ...) may be initialised ONE way per pair where an
;;     occupation stands as the window opens; usually absent
;;   - declare one population group per country (sanctions and attacks
;;     need the target's population to exist)
;;   - initialise (economy ?c) for every country

(define (domain cameo-toy)
  (:requirements :strips :typing :negative-preconditions
                 :disjunctive-preconditions :equality :numeric-fluents)
  (:types country group)

  (:predicates
    ;; security ladder levels (mutually exclusive, symmetric by invariant)
    (neutral     ?s - country ?t - country)
    (tense       ?s - country ?t - country)
    (hostile     ?s - country ?t - country)
    (in-conflict ?s - country ?t - country)
    ;; economic track, ORTHOGONAL to the ladder (symmetric by invariant):
    ;; standing trade/economic partnership — tense + partners is legal
    (partners    ?s - country ?t - country)
    ;; diplomatic / material state
    (talks       ?s - country ?t - country)  ; symmetric by invariant
    (sanctions   ?s - country ?t - country)  ; directed: ?s sanctions ?t
    (aid         ?s - country ?t - country)  ; directed: ?s aids ?t
    (mobilized   ?a - country ?t - country)  ; directed: ?a's forces are
                                             ; massed against ?t — one
                                             ; front per pair, several
                                             ; fronts per country
    (occupies    ?a - country ?b - country)  ; directed: ?a's forces hold
                                             ; ?b's ground — seized when a
                                             ; defense collapses, returned
                                             ; by withdrawal; reportable
                                             ; like sanctions/aid (v14)
    ;; alignment — symmetric: write both ways; DYNAMIC since v11
    ;; (balancing, bandwagoning, renunciation)
    (allied      ?a - country ?b - country)
    ;; static traits (set once in :init, never changed)
    (major-power ?c - country)               ; long-range strike reach
    (adjacent    ?a - country ?b - country)  ; symmetric: write both ways
    (revisionist ?c - country)               ; initiates disputes from neutral
    (dependent   ?a - country ?b - country)  ; directed: ?a's economy leans
                                             ; on ?b — write ONE way only
                                             ; (records the asymmetry)
    ;; domestic strand
    (population-of ?p - group ?g - country)  ; static
    (discontent  ?p - group ?g - country)
    (protesting  ?p - group ?g - country)
    (repressed   ?p - group ?g - country)
    (uprising    ?p - group ?g - country)
    (reformed    ?g - country))

  (:functions
    (economy ?c - country))                  ; national capacity pool


  ;; CAMEO 10: Demand — a revisionist power picks a dispute
  (:action demand
    :parameters (?s ?t - country)
    :precondition (and (revisionist ?s) (neutral ?s ?t) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (not (neutral ?s ?t)) (not (neutral ?t ?s))))

  ;; CAMEO 10/13: Diversionary escalation — a leader facing protests picks
  ;; a foreign dispute to rally the public (protest pauses, grievance stays)
  (:action divert
    :parameters (?g ?t - country ?p - group)
    :precondition (and (population-of ?p ?g) (protesting ?p ?g)
                       (neutral ?g ?t))
    :effect (and (tense ?g ?t) (tense ?t ?g)
                 (not (neutral ?g ?t)) (not (neutral ?t ?g))
                 (not (protesting ?p ?g))))

  ;; CAMEO 11: Disapprove — repression sours foreign relations
  (:action condemn
    :parameters (?s ?g - country ?p - group)
    :precondition (and (repressed ?p ?g) (neutral ?s ?g))
    :effect (and (tense ?s ?g) (tense ?g ?s)
                 (not (neutral ?s ?g)) (not (neutral ?g ?s))))

  ;; CAMEO 13: Threaten — escalation; threats cut open talks
  (:action threaten
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (hostile ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))))

  ;; CAMEO 17: Coerce — impose sanctions; economic pain breeds discontent,
  ;; costs the imposer trade, and erodes the target's war capacity. A fresh
  ;; package shaves 1 (standing regimes are priced into grounded
  ;; economies); coalitions outpace any single imposer. On a partner dyad
  ;; with a recorded dependence direction the asymmetric variants below
  ;; are forced instead — this symmetric price covers strangers, severed
  ;; dyads, and entangled peers (no dependence entry by curation).
  ;; Capacity gate: initiating needs the weight to squeeze (economy within
  ;; 2 below the target's, or better); answering a standing package from
  ;; the target is free — counter-sanctions, not initiation
  (:action impose-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (population-of ?p ?t)
                       (or (not (partners ?s ?t))
                           (and (not (dependent ?s ?t))
                                (not (dependent ?t ?s))))
                       (or (> (+ (economy ?s) 2) (economy ?t))
                           (sanctions ?t ?s)))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?t) 1)
                 (decrease (economy ?s) 1)))

  ;; CAMEO 17: Coerce — cut off a partner that depends on you: leverage.
  ;; The severing premium falls on the dependent side (-2 vs the imposer's
  ;; -1), so a dominant partner can strangle a dependent minnow below the
  ;; war floors alone — no coalition needed. Requires the standing tie:
  ;; the premium prices the cutoff, follow-up packages are plain
  (:action sanction-dependent
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (population-of ?p ?t)
                       (partners ?s ?t) (dependent ?t ?s))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?t) 2)
                 (decrease (economy ?s) 1)))

  ;; CAMEO 17: Coerce — sanction the partner YOU depend on: self-harm at
  ;; a premium. The imposer pays -2 to the target's -1: cutting off your
  ;; own supplier costs you more than it costs them
  (:action sanction-supplier
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (population-of ?p ?t)
                       (partners ?s ?t) (dependent ?s ?t))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?s) 2)
                 (decrease (economy ?t) 1)))

  ;; CAMEO 15: Exhibit force posture — guns vs butter, per front. ?t is
  ;; the AIMING: forces are massed against ?t specifically, and only
  ;; deter (and enable war) on that front. A country can open several
  ;; fronts, one beat and one economy point each — every front is an
  ;; army group. The per-front guard closes the padding gap: numeric
  ;; effects exempt an action from the no-vacuous-steps check, so
  ;; re-mobilizing an open front would be admissible padding
  (:action mobilize
    :parameters (?a ?t - country)
    :precondition (and (hostile ?a ?t) (not (mobilized ?a ?t))
                       (>= (economy ?a) 2) (not (= ?a ?t)))
    :effect (and (mobilized ?a ?t)
                 (decrease (economy ?a) 1)))

  ;; CAMEO 15: Back an ally — the POLITICAL move: side with a warring
  ;; ally by jumping the ladder straight to hostility with the aggressor
  ;; (from neutral or tense standing; deleting a level that does not hold
  ;; is a no-op, so both are cleared unconditionally). The military entry
  ;; is join-war, below.
  (:action back-ally
    :parameters (?x ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (allied ?x ?t)
                       (or (neutral ?x ?s) (tense ?x ?s)))
    :effect (and (hostile ?x ?s) (hostile ?s ?x)
                 (not (neutral ?x ?s)) (not (neutral ?s ?x))
                 (not (tense ?x ?s)) (not (tense ?s ?x))))

  ;; CAMEO 19: Join an ally's war — the third war-entry gate: no shared
  ;; border or strike range needed, the alliance is the road in. Same
  ;; ladder mechanics and deterrence margin as attack/strike — an ally
  ;; without the margin against a mobilized aggressor is deterred from
  ;; direct entry and can only fund the war (provide-aid): patrons fund,
  ;; peers fight. A second front breeds war-weariness in the aggressor.
  (:action join-war
    :parameters (?x ?s ?t - country ?p - group)
    :precondition (and (in-conflict ?s ?t) (allied ?x ?t)
                       (hostile ?x ?s) (mobilized ?x ?s)
                       (population-of ?p ?s) (not (= ?x ?s))
                       (>= (economy ?x) 3)
                       (or (not (mobilized ?s ?x))
                           (> (economy ?x) (+ (economy ?s) 1))))
    :effect (and (in-conflict ?x ?s) (in-conflict ?s ?x)
                 (not (hostile ?x ?s)) (not (hostile ?s ?x))
                 (not (talks ?x ?s)) (not (talks ?s ?x))
                 (not (partners ?x ?s)) (not (partners ?s ?x))
                 (not (allied ?x ?s)) (not (allied ?s ?x))
                 (discontent ?p ?s)
                 (decrease (economy ?x) 2)
                 (decrease (economy ?s) 2)))

  ;; CAMEO 19: Fight — ground assault, needs a shared border, a funded war
  ;; chest, and either an unmobilized target or a clear economic margin
  ;; (deterrence); war is mutual, cuts talks, costs both sides, and
  ;; invasion breeds discontent in the target
  (:action attack
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (mobilized ?s ?t) (adjacent ?s ?t)
                       (population-of ?p ?t)
                       (>= (economy ?s) 3)
                       (or (not (mobilized ?t ?s))
                           (> (economy ?s) (+ (economy ?t) 1))))
    :effect (and (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (not (allied ?s ?t)) (not (allied ?t ?s))
                 (discontent ?p ?t)
                 (decrease (economy ?s) 2)
                 (decrease (economy ?t) 2)))

  ;; CAMEO 19: Fight — long-range strike, major powers only (no border
  ;; needed, higher price tag); same consequences and deterrence gate
  (:action strike
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (mobilized ?s ?t) (major-power ?s)
                       (population-of ?p ?t) (not (= ?s ?t))
                       (>= (economy ?s) 4)
                       (or (not (mobilized ?t ?s))
                           (> (economy ?s) (+ (economy ?t) 1))))
    :effect (and (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (not (allied ?s ?t)) (not (allied ?t ?s))
                 (discontent ?p ?t)
                 (decrease (economy ?s) 2)
                 (decrease (economy ?t) 2)))

  ;; CAMEO 19: Sustained offensive — grinding an ongoing war: cheaper for
  ;; the attacker than for the target, sows war-weariness; unaffordable
  ;; once the war chest empties, which is how wars burn out
  (:action offensive
    :parameters (?s ?t - country ?p - group)
    :precondition (and (in-conflict ?s ?t) (mobilized ?s ?t)
                       (population-of ?p ?t)
                       (>= (economy ?s) 2))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?s) 1)
                 (decrease (economy ?t) 2)))

  ;; CAMEO 04: Consult — open talks
  (:action consult
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (not (= ?s ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))

  ;; CAMEO 045: Mediate — a third party on workable terms with both sides
  ;; (security-neutral, or a trade partner: friends of the wallet broker
  ;; too) re-opens talks under hostility
  (:action mediate
    :parameters (?m ?s ?t - country)
    :precondition (and (hostile ?s ?t) (not (= ?s ?t))
                       (or (neutral ?m ?s) (partners ?m ?s))
                       (or (neutral ?m ?t) (partners ?m ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))

  ;; CAMEO 046: Mediate during open conflict — third party re-opens talks
  (:action mediate-conflict
    :parameters (?m ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (not (= ?s ?t))
                       (or (neutral ?m ?s) (partners ?m ?s))
                       (or (neutral ?m ?t) (partners ?m ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))

  ;; CAMEO 087: Ceasefire — de-escalate in-conflict -> hostile (requires
  ;; talks); free: the exhausted party can always blink
  (:action ceasefire
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (hostile ?t ?s)
                 (not (in-conflict ?s ?t)) (not (in-conflict ?t ?s))))

  ;; CAMEO 08: Yield — de-escalate hostile -> tense (requires talks);
  ;; the yielder lifts its own sanctions
  (:action deescalate
    :parameters (?s ?t - country)
    :precondition (and (hostile ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (sanctions ?s ?t))))

  ;; CAMEO 05: Engage in diplomatic cooperation — de-escalate tense -> neutral
  (:action negotiate
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (neutral ?s ?t) (neutral ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))))

  ;; CAMEO 07: Provide aid — the OPENING transfer: a material gesture
  ;; that establishes the economic tie (partners) without moving the
  ;; security ladder. Wartime patronage is sustain-ally, below (the
  ;; action-split idiom: directed mobilization gives the wartime
  ;; branch a front parameter the opening gesture has no use for)
  (:action provide-aid
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (partners ?s ?t))
                       (not (sanctions ?s ?t)) (not (sanctions ?t ?s))
                       (>= (economy ?s) 1) (not (= ?s ?t)))
    :effect (and (aid ?s ?t)
                 (partners ?s ?t) (partners ?t ?s)
                 (decrease (economy ?s) 1)
                 (increase (economy ?t) 1)))

  ;; CAMEO 07: Sustain an ally — wartime patronage: the tap stays open
  ;; only while the receiver has forces massed on some front (?adv is
  ;; the front being funded), so there is no peacetime aid-spam
  ;; (numeric effects exempt an action from the no-vacuous-steps
  ;; check; the narrative repetition cap bounds the rest)
  (:action sustain-ally
    :parameters (?s ?t ?adv - country)
    :precondition (and (partners ?s ?t) (mobilized ?t ?adv)
                       (>= (economy ?s) 1) (not (= ?s ?t))
                       (not (= ?s ?adv)) (not (= ?t ?adv)))
    :effect (and (aid ?s ?t)
                 (decrease (economy ?s) 1)
                 (increase (economy ?t) 1)))

  ;; CAMEO 06: Engage in material cooperation — two countries at
  ;; security-neutral partner up mutually, no patronage gradient; gives
  ;; calm futures a real positive move. Boolean-only effects, so the
  ;; no-vacuous-steps check (plus the guard) forbids re-forging. A
  ;; standing sanctions regime in either direction blocks the tie
  ;; (v14, and provide-aid alike): decoupling is not papered over —
  ;; relief first, ties second
  (:action forge-ties
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (partners ?s ?t))
                       (not (sanctions ?s ?t)) (not (sanctions ?t ?s))
                       (not (= ?s ?t)))
    :effect (and (partners ?s ?t) (partners ?t ?s)))

  ;; CAMEO 0872: Demobilize — stand down one front. Boolean delete
  ;; only, so the no-vacuous-steps check allows it once per open front
  ;; and the justification anchor is the outcome (a stand-down that
  ;; lasts to the horizon is a mark; one that is re-mobilized over was
  ;; a flip-flop and reads as such). A full stand-down is one beat per
  ;; front — which is how it reads in the news, too. Mid-war
  ;; stand-downs are priced, not forbidden here (see the v8 header).
  (:action demobilize
    :parameters (?a ?t - country)
    :precondition (and (mobilized ?a ?t) (not (= ?a ?t)))
    :effect (not (mobilized ?a ?t)))

  ;; CAMEO 06: Recover — peacetime rebuilding: +1 economy per beat.
  ;; The v9 guns-vs-butter gate (not (mobilized ?c)) meant "no forces
  ;; massed against ANYONE" — a universal this fragment cannot state
  ;; over the directed fluent, so the gate moves to the pricing layer
  ;; (the standing mechanics-vs-pricing idiom): rebuilding while
  ;; forces are massed is legal and priced, and the narrative
  ;; repetition cap bounds recover spam.
  (:action recover
    :parameters (?c - country)
    :precondition (and )
    :effect (and (increase (economy ?c) 1)))

  ;; CAMEO 0841: Ease sanctions — explicit relief by the imposer, once
  ;; the dyad has cooled below hostility. The landmark event resolution
  ;; futures were missing: v7 sanctions could only die as a side effect
  ;; of the TARGET's deescalate. Since v14 relief calms the street the
  ;; package radicalized — the discontent clears with the regime (an
  ;; approximation: one relief clears it whatever mix of causes sowed
  ;; it; deleting an absent fluent is a no-op)
  (:action lift-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (sanctions ?s ?t) (population-of ?p ?t)
                       (not (hostile ?s ?t)) (not (in-conflict ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))

  ;; CAMEO 19: Skirmish — a limited clash between hostile neighbors:
  ;; war-like texture without war. The ladder stays where it is, the
  ;; target pays a point of economy — and the clash radicalizes the
  ;; target's public (discontent), so an incident can be ANSWERED:
  ;; protest, crackdown, diversion and condemnation all become
  ;; reachable children of a border clash instead of the clash being
  ;; narratively terminal. Sub-threshold violence needs no
  ;; mobilization and no deterrence margin — that is what makes it an
  ;; incident and not an attack.
  (:action skirmish
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (adjacent ?s ?t)
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) 1)))

  ;; CAMEO 16: Reduce relations — expel diplomats: cut the channels
  ;; without climbing the ladder (threaten escalates AND cuts talks;
  ;; expulsion signals displeasure in place). Requires standing talks:
  ;; expelling from a dyad with no channels would change nothing
  (:action expel-diplomats
    :parameters (?s ?t - country)
    :precondition (and (talks ?s ?t) (not (= ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t)))
    :effect (and (not (talks ?s ?t)) (not (talks ?t ?s))))

  ;; CAMEO 07: Arm an ally — the patron puts a threatened ally on a
  ;; war footing at its own expense: the client gets the posture
  ;; without paying mobilize's cost — deterrence bought from outside.
  ;; ?adv is the licensing adversary (like mobilize's ?t): the ally
  ;; must actually be threatened for the arms to flow
  (:action arm-ally
    :parameters (?s ?t ?adv - country)
    :precondition (and (allied ?s ?t) (not (mobilized ?t ?adv))
                       (or (hostile ?t ?adv) (in-conflict ?t ?adv))
                       (>= (economy ?s) 1)
                       (not (= ?s ?t)) (not (= ?t ?adv)) (not (= ?s ?adv)))
    :effect (and (mobilized ?t ?adv)
                 (decrease (economy ?s) 1)))

  ;; CAMEO 057: Form an alliance — BALANCING: two countries on
  ;; workable terms align against a shared threat. The threat
  ;; parameter is the cause — both members must be hostile-or-worse
  ;; with ?c — so a formed alliance always has a reason the plot
  ;; machinery can read
  (:action form-alliance
    :parameters (?a ?b ?c - country)
    :precondition (and (not (allied ?a ?b))
                       (or (neutral ?a ?b) (partners ?a ?b))
                       (or (hostile ?a ?c) (in-conflict ?a ?c))
                       (or (hostile ?b ?c) (in-conflict ?b ?c))
                       (not (= ?a ?b)) (not (= ?a ?c)) (not (= ?b ?c)))
    :effect (and (allied ?a ?b) (allied ?b ?a)))

  ;; CAMEO 16: Defect — BANDWAGONING: ?a abandons its alliance with
  ;; ?b for a clearly stronger patron it already trades with —
  ;; defection follows the money. The old dyad's ladder is untouched:
  ;; souring is its own (priced) story
  (:action defect-to
    :parameters (?a ?b ?c - country)
    :precondition (and (allied ?a ?b) (not (allied ?a ?c))
                       (partners ?a ?c) (neutral ?a ?c)
                       (> (economy ?c) (economy ?b))
                       (not (= ?a ?b)) (not (= ?a ?c)) (not (= ?b ?c)))
    :effect (and (not (allied ?a ?b)) (not (allied ?b ?a))
                 (allied ?a ?c) (allied ?c ?a)))

  ;; CAMEO 16: Renounce an alliance — an alliance does not survive a
  ;; live dispute: either member can formally end it once the dyad is
  ;; tense or worse
  (:action renounce-alliance
    :parameters (?a ?b - country)
    :precondition (and (allied ?a ?b) (not (= ?a ?b))
                       (or (tense ?a ?b) (hostile ?a ?b)
                           (in-conflict ?a ?b)))
    :effect (and (not (allied ?a ?b)) (not (allied ?b ?a))))

  ;; CAMEO 14: Protest
  (:action protest
    :parameters (?p - group ?g - country)
    :precondition (and (population-of ?p ?g) (discontent ?p ?g))
    :effect (protesting ?p ?g))

  ;; CAMEO 175: Use repression
  (:action crackdown
    :parameters (?g - country ?p - group)
    :precondition (protesting ?p ?g)
    :effect (and (repressed ?p ?g) (not (protesting ?p ?g))))

  ;; CAMEO 08: Yield — concede to protesters
  (:action concede
    :parameters (?g - country ?p - group)
    :precondition (protesting ?p ?g)
    :effect (and (reformed ?g)
                 (not (protesting ?p ?g))
                 (not (discontent ?p ?g))))

  ;; CAMEO 08: Yield to pressure — the street ends wars: a government
  ;; at war, facing protests at home, takes the ceasefire because of
  ;; the pressure (ceasefire's mechanics, a domestic reader — the
  ;; action-split idiom). No talks needed: capitulation to the street
  ;; is unilateral. The protests persist — peace does not itself
  ;; clear the grievance
  (:action yield-to-pressure
    :parameters (?g ?t - country ?p - group)
    :precondition (and (in-conflict ?g ?t)
                       (population-of ?p ?g) (protesting ?p ?g)
                       (not (= ?g ?t)))
    :effect (and (hostile ?g ?t) (hostile ?t ?g)
                 (not (in-conflict ?g ?t)) (not (in-conflict ?t ?g))))

  ;; CAMEO 14: Rise up — a crackdown that fails radicalizes: protest
  ;; under standing repression boils over into open uprising. The
  ;; point of no return on the domestic ladder. (Named rise-up: UP
  ;; requires action and fluent names to be distinct)
  (:action rise-up
    :parameters (?p - group ?g - country)
    :precondition (and (population-of ?p ?g) (protesting ?p ?g)
                       (repressed ?p ?g))
    :effect (and (uprising ?p ?g)
                 (not (protesting ?p ?g))))

  ;; CAMEO 14: The government falls — the uprising resolves in
  ;; collapse: a new leadership reforms, the unrest clears, and the
  ;; turmoil costs a point of economy
  (:action government-falls
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (uprising ?p ?g))
    :effect (and (reformed ?g)
                 (not (uprising ?p ?g))
                 (not (discontent ?p ?g))
                 (not (repressed ?p ?g))
                 (decrease (economy ?g) 1)))

  ;; CAMEO 11: Disapprove — bystander response to war: a third country
  ;; on neutral terms with a warring party turns against it. No
  ;; alliance needed (that is back-ally) and no repression needed
  ;; (that is condemn): aggression itself is the cause. One rung only
  ;; — outrage opens the road (threaten, impose-sanctions follow), it
  ;; does not jump the ladder
  (:action condemn-aggression
    :parameters (?x ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (neutral ?x ?s))
    :effect (and (tense ?x ?s) (tense ?s ?x)
                 (not (neutral ?x ?s)) (not (neutral ?s ?x))))

  ;; CAMEO 0873: Surrender — the military war terminal: a warring side
  ;; whose war chest is empty capitulates unilaterally (ceasefire's
  ;; mechanics, a battlefield reader — the action-split idiom). No
  ;; talks and no protests needed: collapse is its own reason. The
  ;; loser's front stands down with the capitulation, which exposes it
  ;; to the deterrence gate's surprise-attack branch — the victor's
  ;; restraint is priced, not forced
  (:action surrender
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (<= (economy ?s) 0)
                       (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (hostile ?t ?s)
                 (not (in-conflict ?s ?t)) (not (in-conflict ?t ?s))
                 (not (mobilized ?s ?t))))

  ;; CAMEO 125: Reject mediation — wartime talks fail: either
  ;; belligerent walks out of the mediated channel (mediate-conflict
  ;; is the only way talks exist during open war). The wartime sibling
  ;; of expel-diplomats, which stops at hostile — displeasure
  ;; signalled, the war kept
  (:action reject-mediation
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (talks ?s ?t)
                       (not (= ?s ?t)))
    :effect (and (not (talks ?s ?t)) (not (talks ?t ?s))))

  ;; CAMEO 175: Crush the uprising — the state wins: the uprising is
  ;; put down by force and the street is back under standing
  ;; repression, at a point of economy. The discontent survives — a
  ;; crushed rising settles nothing, so the protest cycle can reignite
  (:action crush-uprising
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (uprising ?p ?g))
    :effect (and (repressed ?p ?g)
                 (not (uprising ?p ?g))
                 (decrease (economy ?g) 1)))

  ;; CAMEO 081: Ease repression — explicit relief on the domestic
  ;; ratchet (the domestic lift-sanctions): a government not currently
  ;; facing the street lifts its standing repression. Amnesty under
  ;; live protest or uprising would be concession, not relief — those
  ;; readers are concede and government-falls
  (:action ease-repression
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (repressed ?p ?g)
                       (not (protesting ?p ?g)) (not (uprising ?p ?g)))
    :effect (not (repressed ?p ?g)))

  ;; CAMEO 162: Reduce or stop aid — the tap gets a shutoff: a patron
  ;; cuts off a client once the dyad sours. The coercion rung below
  ;; sanctions: the tie ends, nothing else moves
  (:action cut-aid
    :parameters (?s ?t - country)
    :precondition (and (aid ?s ?t) (not (= ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t)
                           (in-conflict ?s ?t)))
    :effect (not (aid ?s ?t)))

  ;; CAMEO 0841: Reward reform — the payoff event: the imposer lifts
  ;; sanctions on a target that reformed, even under standing
  ;; hostility. lift-sanctions' complement (the action-split idiom):
  ;; below hostility the plain relief applies, at hostile-or-worse
  ;; only reform buys it — the sanctions-strangle arc's terminal.
  ;; Like lift-sanctions, relief calms the street (v14)
  (:action reward-reform
    :parameters (?s ?t - country ?p - group)
    :precondition (and (sanctions ?s ?t) (reformed ?t)
                       (population-of ?p ?t)
                       (or (hostile ?s ?t) (in-conflict ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))

  ;; CAMEO 192: Occupy territory — wars get stakes: seizure when the
  ;; defense collapses. Needs the war, the front (you occupy with the
  ;; army you have pointed there), the border (majors can strike from
  ;; range but occupation is a ground act), and a defender whose war
  ;; chest is empty — surrender's gate, read from the other side.
  ;; No occupier floor: the army is already there. Occupation
  ;; radicalizes the occupied public
  (:action occupy
    :parameters (?s ?t - country ?p - group)
    :precondition (and (in-conflict ?s ?t) (mobilized ?s ?t)
                       (adjacent ?s ?t) (population-of ?p ?t)
                       (not (occupies ?s ?t))
                       (<= (economy ?t) 0))
    :effect (and (occupies ?s ?t)
                 (discontent ?p ?t)))

  ;; CAMEO 0874: Withdraw — return the seized ground once the
  ;; shooting has stopped: the material concession de-escalation was
  ;; missing, and resolution futures' landmark. Gated on the war
  ;; being over (withdrawal under fire would be retreat — a
  ;; different event this fragment does not tell)
  (:action withdraw
    :parameters (?s ?t - country)
    :precondition (and (occupies ?s ?t)
                       (not (in-conflict ?s ?t)) (not (= ?s ?t)))
    :effect (not (occupies ?s ?t)))

  ;; CAMEO 172: Backslide — the reforms are rolled back: (reformed ?g)
  ;; stops being a one-way eternal mark, and the reneging re-sows
  ;; discontent — so reform, collect the relief (reward-reform),
  ;; renege is a tellable scam, and the rolled-back-reforms report
  ;; line becomes reachable
  (:action backslide
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (reformed ?g))
    :effect (and (not (reformed ?g))
                 (discontent ?p ?g)))
)
