;; outbreak: an epidemic and the response to it, as a contest between a
;; pathogen and the authorities that answer it.
;;
;; The third full-size topic. Where the cameo topic reads a week of news
;; and tells a story about states, and macrofin reads a panel of financial
;; conditions and tells a story about an economy under funding pressure,
;; this one reads a case series and a policy panel and tells a story about
;; an outbreak: where it goes, what is done about it, who helps, who shuts
;; the door, and whether it is still burning at the close.
;;
;; PRINCIPALS are of three kinds. Countries carry the domestic epidemic
;; state and act through their health authorities (ministry of health and
;; national public health institute, deliberately consolidated into one
;; actor). Institutions are the non-state principals whose acts the record
;; shows as first-class events -- here `who`, the coordinator, whose
;; determinations under the International Health Regulations are dated,
;; published events. And the PATHOGEN is a principal in its own right,
;; because the engine's opposition role requires the antagonist to MOVE on
;; the protagonist and an epidemic curve cannot do that as a state
;; variable. All three kinds are `agent` in the encoding.
;;
;; Treating the pathogen as an actor is a modelling choice with one honest
;; consequence, stated here rather than buried: it has no interests. It
;; gets no motive in the stake table and it can never commit the engine's
;; own-goal, because there is no goal to score against. What it has is a
;; register of moves and a set of conditions under which they are
;; plausible, which is all the contest needs.
;;
;; THREE LADDERS, each single-valued (every move onto a rung clears the
;; rung it came from -- the engine's upshift/downshift derivations assume
;; that):
;;
;;   epidemic, per (pathogen, country) -- the DYADIC ladder, the engine's
;;     stanceAt:  clear -> imported -> clusters -> community
;;     After WHO's own transmission-classification scale (no cases /
;;     sporadic imported cases / clusters of cases / community
;;     transmission), which is the scale WHO situation reports use.
;;   border posture, per (country, country) -- the other dyadic strand,
;;     and OxCGRT's C8 international travel controls indicator with its
;;     five levels collapsed to four:
;;     border-open -> screening -> restricted -> sealed
;;   health-system capacity, per country -- what a response can be paid
;;     out of in beds and staff rather than in supplies:
;;     capacity-ample -> capacity-strained -> capacity-overwhelmed
;;
;; ONE NUMBER, `stockpile`: countermeasures and trained responders on hand
;; -- tests, PPE, therapeutics, vaccine doses, field epidemiologists. It
;; is the engine's `capacity`. Testing, tracing, campaigns and hospital
;; surge spend it; donations, bilateral teams and WHO allocations refill
;; it. Everything else that could have been a number is a ladder instead,
;; which is macrofin's lesson taken deliberately: the compiler cannot mix
;; two fluents in one numeric comparison, so a world that wants five
;; numbers compared against each other cannot be written. Rungs can be
;; compared; numbers mostly cannot.
;;
;; THE STANDING MEASURES are marks rather than a ladder, because they are
;; not ordered -- a country can close schools without closing workplaces.
;; They are the OxCGRT indicators that move independently of each other,
;; and the same shape macrofin uses for the iMaPP instrument families.
;;
;; ACTION CLASSES come from two real taxonomies, tagged below:
;;   [OxCGRT]  the Oxford COVID-19 Government Response Tracker's policy
;;             indicators: C1 school closing, C2 workplace closing,
;;             C3/C4 events and gatherings, C6 stay-at-home, C8
;;             international travel controls, H2 testing policy, H3
;;             contact tracing, H4 emergency investment in healthcare,
;;             H6 facial coverings, H7 vaccination policy
;;   [PHSM]    WHO's public health and social measures taxonomy, whose
;;             top-level categories are individual measures, social and
;;             physical distancing, movement restrictions, surveillance
;;             and response, and drugs and biologics -- and which is the
;;             classification the response actions below are grouped by
;;   [IHR]     the International Health Regulations (2005): notification
;;             (Art. 6), verification, the determination of a public
;;             health emergency of international concern (Art. 12),
;;             temporary recommendations (Art. 15), and the additional
;;             measures rule (Art. 43)
;;
;; The coercive ladder tops out at 4 (`escape-immunity`,
;; `certify-elimination`) -- the engine reads the maximum intensity as the
;; top rung and prices a top-rung move with no prelude as a ladder_jump.

(define (domain outbreak)
  (:requirements :strips :typing :negative-preconditions :equality
                 :numeric-fluents)
  (:types country institution pathogen)

  (:predicates
    ;; ---- the epidemic ladder: WHO's transmission classification -------
    (clear     ?p - pathogen ?c - country)  ; no cases
    (imported  ?p - pathogen ?c - country)  ; sporadic imported cases
    (clusters  ?p - pathogen ?c - country)  ; clusters of cases
    (community ?p - pathogen ?c - country)  ; sustained community transmission

    ;; ---- the border ladder: [OxCGRT] C8 international travel controls --
    (border-open ?a - country ?b - country)  ; C8 = 0, no measures
    (screening   ?a - country ?b - country)  ; C8 = 1, screening arrivals
    (restricted  ?a - country ?b - country)  ; C8 = 2/3, quarantine or ban
    (sealed      ?a - country ?b - country)  ; C8 = 4, border closed

    ;; ---- the health-system ladder --------------------------------------
    (capacity-ample       ?c - country)
    (capacity-strained    ?c - country)
    (capacity-overwhelmed ?c - country)

    ;; ---- standing ties --------------------------------------------------
    (linked   ?a - country ?b - country)  ; a live travel corridor
    (partners ?a - country ?b - country)  ; a standing health partnership
    (supplies ?a - country ?b - country)  ; a is b's source of countermeasures
    (embargo  ?a - country ?b - country)  ; a withholds countermeasures from b

    ;; ---- the institutional record [IHR] ---------------------------------
    (notified             ?i - institution ?c - country)  ; Art. 6
    (assistance-requested ?i - institution ?c - country)
    (mission              ?i - institution ?c - country)  ; a team deployed
    (pheic                ?i - institution ?c - country)  ; Art. 12
    (recommendations      ?i - institution ?c - country)  ; Art. 15

    ;; which institutions coordinate a response at all. Without this the
    ;; solver had any institution on the board "deploying a mission",
    ;; which is not a thing that happens -- the same guard macrofin
    ;; carries as `program-provider`.
    (coordinator ?i - institution)

    ;; ---- standing marks --------------------------------------------------
    (reservoir  ?c - country)  ; where the pathogen's animal reservoir sits
    (emergency  ?c - country)  ; a public-health emergency declared at law
    (contained  ?c - country)  ; the outbreak was brought under control
    (eliminated ?c - country)  ; ...and certified gone

    ;; the standing measures. [OxCGRT] indicator in the comment; these do
    ;; not order each other, so they are marks and not a ladder.
    (testing            ?c - country)  ; H2 testing policy
    (tracing            ?c - country)  ; H3 contact tracing
    (schools-closed     ?c - country)  ; C1
    (workplaces-closed  ?c - country)  ; C2
    (gatherings-banned  ?c - country)  ; C3 + C4
    (stay-at-home       ?c - country)  ; C6
    (masks-required     ?c - country)  ; H6 facial coverings
    (vaccinated         ?c - country)) ; H7 vaccination policy

  (:functions
    (stockpile ?c - country)  ; countermeasures + responders: the country's own resource

    ;; named thresholds, valued in Python and inlined before compilation
    ;; (OutbreakTopic.DOCTRINE). The upstream compiler will not mix two
    ;; fluents on one side of a numeric comparison, so `(>= (stockpile ?c)
    ;; (campaign-floor))` cannot be written as a fluent-to-fluent test;
    ;; the names live here where they are read, the values live where they
    ;; are tuned. Documented as a seam, not hidden.
    ;;
    ;; They are set so that no country's stockpile can ever land at or
    ;; below zero: every floor exceeds the cost it guards. That is a
    ;; deliberate property and it has a consequence the encoding states --
    ;; the engine's kick_when_down charge is structurally quiet in this
    ;; topic.
    (response-floor)      ; what a containment operation needs on hand
    (campaign-floor)      ; what a vaccination campaign needs on hand
    (care-floor)          ; what a hospital surge needs on hand
    (donor-floor)         ; what a donor needs before it can give anything away
    (response-cost)       ; what one response operation costs
    (campaign-cost)       ; what a vaccination campaign costs
    (care-cost)           ; what a hospital surge costs
    (donation-relief)     ; what a bilateral consignment moves
    (mission-relief)      ; what a deployed WHO mission puts in
    (allocation-relief)   ; what a WHO allocation puts in
  )

  ;; ======================================================================
  ;; THE PATHOGEN'S REGISTER -- the antagonist's moves.
  ;;
  ;; These have to be first-class beats, not consequences of state. A run
  ;; is adversarial: if the epidemic only ever appeared as a threshold
  ;; being crossed, the engine's contest spine would find no exchange to
  ;; score and the opposition role would go unpunched.
  ;; ======================================================================

  ;; L1: the index event. Emergence out of the reservoir, with no
  ;; imported case behind it -- which is why it is the one pathogen move
  ;; the engine's `bolt` charge is right to price when the country has no
  ;; link to an outbreak anywhere.
  (:action emerge
    :parameters (?p - pathogen ?c - country)
    :precondition (and (clear ?p ?c) (reservoir ?c))
    :effect (and (imported ?p ?c) (not (clear ?p ?c))))

  ;; L1: importation down a travel corridor from a country where the
  ;; pathogen is already established. Three arguments, and the first two
  ;; are still (actor, target) -- the third is the SOURCE.
  (:action seed
    :parameters (?p - pathogen ?c - country ?d - country)
    :precondition (and (clear ?p ?c) (not (= ?c ?d)) (linked ?c ?d)
                       (not (sealed ?c ?d))
                       (or (clusters ?p ?d) (community ?p ?d)))
    :effect (and (imported ?p ?c) (not (clear ?p ?c))))

  ;; L2: local transmission takes hold. Sporadic imported cases become
  ;; clusters, and the outbreak is now the country's own.
  (:action establish
    :parameters (?p - pathogen ?c - country)
    :precondition (and (imported ?p ?c))
    :effect (and (clusters ?p ?c) (not (imported ?p ?c))))

  ;; L2: the second wave, back through a door that was closed. Costlier
  ;; to the telling than a first arrival, because a country that
  ;; contained it once is a country that knows how.
  (:action resurge
    :parameters (?p - pathogen ?c - country)
    :precondition (and (clear ?p ?c) (contained ?c))
    :effect (and (imported ?p ?c) (not (clear ?p ?c)) (not (contained ?c))))

  ;; L3: the wave. Clusters become sustained community transmission.
  (:action surge
    :parameters (?p - pathogen ?c - country)
    :precondition (and (clusters ?p ?c))
    :effect (and (community ?p ?c) (not (clusters ?p ?c))))

  ;; L3: the hospitals fill. Two variants, because the fragment has no
  ;; conditional effects and the rung being stepped down from differs.
  (:action overwhelm-care
    :parameters (?p - pathogen ?c - country)
    :precondition (and (community ?p ?c) (capacity-ample ?c))
    :effect (and (capacity-strained ?c) (not (capacity-ample ?c))))

  (:action overwhelm-care-strained
    :parameters (?p - pathogen ?c - country)
    :precondition (and (community ?p ?c) (capacity-strained ?c))
    :effect (and (capacity-overwhelmed ?c) (not (capacity-strained ?c))))

  ;; L4: the top rung. A variant the countermeasures no longer see --
  ;; immune escape, and with it everything the campaign bought.
  (:action escape-immunity
    :parameters (?p - pathogen ?c - country)
    :precondition (and (clusters ?p ?c) (vaccinated ?c))
    :effect (and (community ?p ?c) (not (clusters ?p ?c))
                 (not (vaccinated ?c))))

  ;; ======================================================================
  ;; THE PATHOGEN'S CONCILIATORY REGISTER -- sign-neg, and therefore
  ;; gated.
  ;;
  ;; Transmission falling for no reason is this topic's central
  ;; implausibility, and it is the exact counterpart of macrofin's
  ;; confidence returning for no reason. The engine's thaw_from_nowhere
  ;; charges these unless the topic's driver menu (outbreak.lp) found a
  ;; reason; what counts as a reason for an epidemic curve to bend is
  ;; irreducibly topical -- it is the substance of this topic -- so the
  ;; whole menu lives there.
  ;; ======================================================================

  (:action wane
    :parameters (?p - pathogen ?c - country)
    :precondition (and (community ?p ?c))
    :effect (and (clusters ?p ?c) (not (community ?p ?c))))

  (:action recede
    :parameters (?p - pathogen ?c - country)
    :precondition (and (clusters ?p ?c))
    :effect (and (imported ?p ?c) (not (clusters ?p ?c))))

  ;; ======================================================================
  ;; THE STATE AGAINST THE PATHOGEN -- the other half of the spine.
  ;;
  ;; These are dyadic on purpose. The engine's @3 exchange objective
  ;; scores a spine beat only when the pair carries a beat the other way,
  ;; so a response register written as unary authority acts would leave
  ;; the contest a monologue however much the authority did.
  ;; ======================================================================

  ;; L1: [PHSM surveillance and response] find the imported cases and
  ;; isolate them before they seed anything. Needs a testing policy --
  ;; you cannot isolate what you have not found.
  (:action screen-and-isolate
    :parameters (?c - country ?p - pathogen)
    :precondition (and (imported ?p ?c) (testing ?c)
                       (>= (stockpile ?c) (response-floor)))
    :effect (and (clear ?p ?c) (not (imported ?p ?c))
                 (decrease (stockpile ?c) (response-cost))))

  ;; L2: [PHSM distancing / movement] break the chains of transmission.
  ;; The wave is pushed back down to clusters, and it takes a standing
  ;; measure to do it -- which is what makes the measures matter to the
  ;; story rather than being scenery.
  (:action suppress-transmission
    :parameters (?c - country ?p - pathogen)
    :precondition (and (community ?p ?c) (>= (stockpile ?c) (response-floor))
                       (or (stay-at-home ?c) (gatherings-banned ?c)))
    :effect (and (clusters ?p ?c) (not (community ?p ?c))
                 (decrease (stockpile ?c) (response-cost))))

  ;; L2: [PHSM drugs and biologics / OxCGRT H7] the campaign.
  (:action vaccinate
    :parameters (?c - country ?p - pathogen)
    :precondition (and (not (vaccinated ?c))
                       (>= (stockpile ?c) (campaign-floor)))
    :effect (and (vaccinated ?c) (decrease (stockpile ?c) (campaign-cost))))

  ;; L3: containment. Find, test, trace, isolate -- the last clusters put
  ;; out, and the outbreak on the record as controlled.
  (:action contain-outbreak
    :parameters (?c - country ?p - pathogen)
    :precondition (and (clusters ?p ?c) (testing ?c) (tracing ?c)
                       (>= (stockpile ?c) (response-floor)))
    :effect (and (clear ?p ?c) (not (clusters ?p ?c)) (contained ?c)
                 (decrease (stockpile ?c) (response-cost))))

  ;; L4: the top rung from the state's side. Certification needs the
  ;; surveillance still running, because the claim being made is about
  ;; what is NOT being found.
  (:action certify-elimination
    :parameters (?c - country ?p - pathogen)
    :precondition (and (clear ?p ?c) (contained ?c) (testing ?c)
                       (not (eliminated ?c)))
    :effect (and (eliminated ?c)))

  ;; ======================================================================
  ;; [PHSM surveillance and response] SURVEILLANCE AND THE LEGAL BASIS --
  ;; the authority acting on its own system. Neutral background on the
  ;; coercive ladder: these are not moves against anybody, which is
  ;; exactly why the engine's dyadic families leave them alone and the
  ;; topic's own families price them.
  ;; ======================================================================

  ;; [OxCGRT H2] a testing policy: the eyes.
  (:action scale-testing
    :parameters (?c - country)
    :precondition (and (not (testing ?c)) (>= (stockpile ?c) (response-floor)))
    :effect (and (testing ?c) (decrease (stockpile ?c) (response-cost))))

  ;; [OxCGRT H3] contact tracing, which testing is the precondition for.
  (:action trace-contacts
    :parameters (?c - country)
    :precondition (and (testing ?c) (not (tracing ?c))
                       (>= (stockpile ?c) (response-floor)))
    :effect (and (tracing ?c) (decrease (stockpile ?c) (response-cost))))

  ;; standing the surveillance down. The loosening half of the pair, and
  ;; the reason the topic can charge a surveillance whipsaw at all.
  (:action stand-down-surveillance
    :parameters (?c - country)
    :precondition (and (testing ?c))
    :effect (and (not (testing ?c)) (not (tracing ?c))))

  (:action declare-emergency
    :parameters (?c - country)
    :precondition (and (not (emergency ?c)))
    :effect (and (emergency ?c)))

  (:action end-emergency
    :parameters (?c - country)
    :precondition (and (emergency ?c))
    :effect (and (not (emergency ?c))))

  ;; [OxCGRT H4] emergency investment in healthcare: field hospitals,
  ;; surge staffing, ventilators. Buys back a rung of the capacity ladder
  ;; and costs the stockpile to do it.
  (:action surge-hospitals
    :parameters (?c - country)
    :precondition (and (capacity-overwhelmed ?c) (>= (stockpile ?c) (care-floor)))
    :effect (and (capacity-strained ?c) (not (capacity-overwhelmed ?c))
                 (decrease (stockpile ?c) (care-cost))))

  ;; the system recovers once the outbreak is off it. Not something an
  ;; authority buys -- something a quiet quarter gives back.
  (:action rebuild-capacity
    :parameters (?c - country)
    :precondition (and (capacity-strained ?c) (contained ?c))
    :effect (and (capacity-ample ?c) (not (capacity-strained ?c))))

  ;; ======================================================================
  ;; [PHSM distancing and movement restrictions / OxCGRT C1-C6] THE
  ;; STANDING MEASURES, each with its reversal.
  ;;
  ;; The preconditions are deliberately thin. A stay-at-home order in a
  ;; country the pathogen has never reached is not impossible -- it is
  ;; implausible, and implausible is what the topic's charge families are
  ;; for. Writing the epidemiology into the preconditions instead would
  ;; make the whole coherence family unreachable.
  ;; ======================================================================

  (:action close-schools
    :parameters (?c - country)
    :precondition (and (not (schools-closed ?c)))
    :effect (and (schools-closed ?c)))

  (:action reopen-schools
    :parameters (?c - country)
    :precondition (and (schools-closed ?c))
    :effect (and (not (schools-closed ?c))))

  (:action close-workplaces
    :parameters (?c - country)
    :precondition (and (not (workplaces-closed ?c)))
    :effect (and (workplaces-closed ?c)))

  (:action reopen-workplaces
    :parameters (?c - country)
    :precondition (and (workplaces-closed ?c))
    :effect (and (not (workplaces-closed ?c))))

  (:action ban-gatherings
    :parameters (?c - country)
    :precondition (and (not (gatherings-banned ?c)))
    :effect (and (gatherings-banned ?c)))

  (:action allow-gatherings
    :parameters (?c - country)
    :precondition (and (gatherings-banned ?c))
    :effect (and (not (gatherings-banned ?c))))

  ;; the heaviest measure on the scale, and the only one that needs the
  ;; legal basis: confining a population takes an emergency power.
  (:action order-stay-at-home
    :parameters (?c - country)
    :precondition (and (not (stay-at-home ?c)) (emergency ?c))
    :effect (and (stay-at-home ?c)))

  (:action lift-stay-at-home
    :parameters (?c - country)
    :precondition (and (stay-at-home ?c))
    :effect (and (not (stay-at-home ?c))))

  ;; [PHSM individual measures / OxCGRT H6]
  (:action mandate-masks
    :parameters (?c - country)
    :precondition (and (not (masks-required ?c)))
    :effect (and (masks-required ?c)))

  (:action lift-masks
    :parameters (?c - country)
    :precondition (and (masks-required ?c))
    :effect (and (not (masks-required ?c))))

  ;; ======================================================================
  ;; [OxCGRT C8 / IHR Art. 43] THE BORDER -- one country acting on
  ;; another, and the place where an outbreak becomes an inter-state
  ;; contest. Every step needs a live corridor: a control on a route
  ;; nobody travels is not a measure.
  ;; ======================================================================

  (:action screen-arrivals
    :parameters (?a - country ?b - country)
    :precondition (and (border-open ?a ?b) (not (= ?a ?b)) (linked ?a ?b))
    :effect (and (screening ?a ?b) (not (border-open ?a ?b))))

  (:action quarantine-arrivals
    :parameters (?a - country ?b - country)
    :precondition (and (screening ?a ?b) (not (= ?a ?b)))
    :effect (and (restricted ?a ?b) (not (screening ?a ?b))))

  (:action seal-border
    :parameters (?a - country ?b - country)
    :precondition (and (restricted ?a ?b) (not (= ?a ?b)))
    :effect (and (sealed ?a ?b) (not (restricted ?a ?b))))

  ;; withholding countermeasures. Export controls on tests, PPE and
  ;; doses: the coercive move that costs the mover nothing and the target
  ;; everything.
  (:action withhold-supplies
    :parameters (?a - country ?b - country)
    :precondition (and (supplies ?a ?b) (not (= ?a ?b)) (not (embargo ?a ?b)))
    :effect (and (embargo ?a ?b)))

  ;; ---- and the way back down --------------------------------------------

  (:action ease-arrivals
    :parameters (?a - country ?b - country)
    :precondition (and (sealed ?a ?b) (not (= ?a ?b)))
    :effect (and (restricted ?a ?b) (not (sealed ?a ?b))))

  (:action reopen-border
    :parameters (?a - country ?b - country)
    :precondition (and (restricted ?a ?b) (not (= ?a ?b)))
    :effect (and (screening ?a ?b) (not (restricted ?a ?b))))

  (:action resume-travel
    :parameters (?a - country ?b - country)
    :precondition (and (screening ?a ?b) (not (= ?a ?b)))
    :effect (and (border-open ?a ?b) (not (screening ?a ?b))))

  (:action lift-embargo
    :parameters (?a - country ?b - country)
    :precondition (and (embargo ?a ?b) (not (= ?a ?b)))
    :effect (and (not (embargo ?a ?b))))

  ;; a bilateral consignment: doses, tests, PPE. The donor needs a real
  ;; surplus -- a country giving away what it does not have is the
  ;; topic's `upstream_donation` charge, not a precondition.
  (:action donate-countermeasures
    :parameters (?a - country ?b - country)
    :precondition (and (not (= ?a ?b)) (not (embargo ?a ?b))
                       (>= (stockpile ?a) (donor-floor)))
    :effect (and (increase (stockpile ?b) (donation-relief))
                 (decrease (stockpile ?a) (donation-relief))))

  ;; a bilateral response team. It brings what money cannot: field
  ;; epidemiologists, and with them the surveillance the receiving
  ;; country did not have. Needs a standing partnership, which on most
  ;; boards leaves exactly one candidate -- this topic's version of
  ;; macrofin's scarce swap line.
  (:action deploy-team
    :parameters (?a - country ?b - country)
    :precondition (and (partners ?a ?b) (not (= ?a ?b))
                       (>= (stockpile ?a) (response-floor)))
    :effect (and (testing ?b) (tracing ?b)
                 (decrease (stockpile ?a) (response-cost))))

  ;; ======================================================================
  ;; [IHR] THE COORDINATOR -- notify, request, deploy, determine.
  ;;
  ;; The International Health Regulations are a treaty with named
  ;; articles and dated obligations, which is what makes this half of the
  ;; domain a taxonomy rather than an invention.
  ;; ======================================================================

  ;; [IHR Art. 6] notification: a State Party shall notify WHO within 24
  ;; hours of assessing an event that may constitute an emergency of
  ;; international concern. The cheapest thing on the board, and the one
  ;; the record most often shows arriving late.
  (:action notify-who
    :parameters (?c - country ?i - institution)
    :precondition (and (coordinator ?i) (not (notified ?i ?c)))
    :effect (and (notified ?i ?c)))

  (:action request-assistance
    :parameters (?c - country ?i - institution)
    :precondition (and (coordinator ?i) (not (mission ?i ?c)))
    :effect (and (assistance-requested ?i ?c)))

  ;; a deployed team, in the shape of the Global Outbreak Alert and
  ;; Response Network: it goes where it is asked.
  (:action deploy-mission
    :parameters (?i - institution ?c - country)
    :precondition (and (assistance-requested ?i ?c) (not (mission ?i ?c))
                       (coordinator ?i))
    :effect (and (mission ?i ?c) (not (assistance-requested ?i ?c))
                 (increase (stockpile ?c) (mission-relief))))

  ;; allocation from the common pool -- the shape of an ACT-A or COVAX
  ;; allocation. It needs the emergency on the record: either a mission
  ;; on the ground or a determination made.
  (:action allocate-countermeasures
    :parameters (?i - institution ?c - country)
    :precondition (and (coordinator ?i)
                       (or (mission ?i ?c) (pheic ?i ?c)))
    :effect (and (increase (stockpile ?c) (allocation-relief))))

  ;; [IHR Art. 12] the determination: a public health emergency of
  ;; international concern. It needs the notification first, because that
  ;; is the instrument that puts the event in front of the Director-
  ;; General at all.
  (:action declare-pheic
    :parameters (?i - institution ?c - country ?p - pathogen)
    :precondition (and (coordinator ?i) (notified ?i ?c) (community ?p ?c)
                       (not (pheic ?i ?c)))
    :effect (and (pheic ?i ?c)))

  ;; [IHR Art. 15] temporary recommendations: what States Parties should
  ;; and should not do, travel measures included. Art. 43 is what makes
  ;; them bite, and the topic's doctrine family is where that lives.
  (:action issue-recommendations
    :parameters (?i - institution ?c - country)
    :precondition (and (pheic ?i ?c) (not (recommendations ?i ?c)))
    :effect (and (recommendations ?i ?c)))

  ;; the emergency ends. It needs the outbreak actually contained, which
  ;; is the whole difference between an emergency ending and one being
  ;; declared over.
  (:action declare-over
    :parameters (?i - institution ?c - country)
    :precondition (and (pheic ?i ?c) (contained ?c))
    :effect (and (not (pheic ?i ?c)) (not (recommendations ?i ?c))))

  (:action close-mission
    :parameters (?i - institution ?c - country)
    :precondition (and (mission ?i ?c) (contained ?c))
    :effect (and (not (mission ?i ?c))))
)
