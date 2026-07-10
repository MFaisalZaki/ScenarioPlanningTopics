;; cameo-toy v5: simplified geopolitical event domain loosely based on the
;; CAMEO event ontology (Conflict and Mediation Event Observations),
;; the coding scheme used for news-derived event data (e.g. GDELT/ICEWS).
;; Each action is tagged with the CAMEO top-level category it abstracts.
;;
;; Changes from v4: COSTS AND DETERRENCE via one numeric fluent,
;; (economy ?c) — a national capacity pool:
;;   - mobilizing needs economy >= 2 and costs 1 (guns vs butter: a
;;     mobilized posture deters but drains);
;;   - deterrence: attacking a MOBILIZED defender requires economic
;;     superiority — (> (economy ?s) (economy ?t)); unmobilized targets can
;;     be surprise-attacked by anyone meeting the war floor;
;;   - war attrition: attack/strike drain both sides; the new `offensive`
;;     action grinds economies and sows war-weariness, so wars burn out —
;;     once the floor is unaffordable only mediation and ceasefire remain:
;;     "who blinks first" becomes a matter of reachability;
;;   - sanction pain: sanctions cost the target 2 and the imposer 1, and
;;     draining a rival below the mobilize/attack floors disarms them;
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
;;      attack, (allied ?a ?b) lets a country enter a war on its ally's
;;      side, (revisionist ?c) gates who initiates disputes from neutral.
;;      Status-quo countries still escalate — but only in response
;;      (condemn, back-ally, divert) or once a dyad is already tense.
;;   3. Strands INTERACT: sanctions, invasion and sustained offensives sow
;;      discontent in the target's population; a leader facing protests can
;;      start a foreign dispute to rally the public (diversionary
;;      escalation).
;;
;; Escalation ladder per dyad:
;;   cooperative <- neutral <-> tense <-> hostile <-> in-conflict
;; (de-escalation steps require open talks; talks under hostility or
;; open conflict come from third-party mediation; open war cuts talks;
;; de-escalation is always FREE — the exhausted party can always blink)
;;
;; Problem conventions:
;;   - initialise every dyad's relation in BOTH directions, equal
;;   - write (adjacent ...) and (allied ...) in both directions
;;   - declare one population group per country (sanctions and attacks
;;     need the target's population to exist)
;;   - initialise (economy ?c) for every country

(define (domain cameo-toy)
  (:requirements :strips :typing :negative-preconditions
                 :disjunctive-preconditions :equality :numeric-fluents)
  (:types country group)

  (:predicates
    ;; dyadic relation levels (mutually exclusive, symmetric by invariant)
    (cooperative ?s - country ?t - country)
    (neutral     ?s - country ?t - country)
    (tense       ?s - country ?t - country)
    (hostile     ?s - country ?t - country)
    (in-conflict ?s - country ?t - country)
    ;; diplomatic / material state
    (talks       ?s - country ?t - country)  ; symmetric by invariant
    (sanctions   ?s - country ?t - country)  ; directed: ?s sanctions ?t
    (aid         ?s - country ?t - country)  ; directed: ?s aids ?t
    (mobilized   ?a - country)
    ;; static traits (set once in :init, never changed)
    (major-power ?c - country)               ; long-range strike reach
    (adjacent    ?a - country ?b - country)  ; symmetric: write both ways
    (allied      ?a - country ?b - country)  ; symmetric: write both ways
    (revisionist ?c - country)               ; initiates disputes from neutral
    ;; domestic strand
    (population-of ?p - group ?g - country)  ; static
    (discontent  ?p - group ?g - country)
    (protesting  ?p - group ?g - country)
    (repressed   ?p - group ?g - country)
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
  ;; costs the imposer trade, and erodes the target's war capacity
  (:action impose-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (population-of ?p ?t))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (decrease (economy ?t) 2)
                 (decrease (economy ?s) 1)))

  ;; CAMEO 15: Exhibit force posture — guns vs butter. The (not (mobilized))
  ;; guard closes a shape-constraint gap: numeric effects exempt an action
  ;; from the no-vacuous-steps check, so re-mobilizing would be admissible
  ;; padding that only burns economy.
  (:action mobilize
    :parameters (?a ?t - country)
    :precondition (and (hostile ?a ?t) (not (mobilized ?a))
                       (>= (economy ?a) 2) (not (= ?a ?t)))
    :effect (and (mobilized ?a)
                 (decrease (economy ?a) 1)))

  ;; CAMEO 15: Back an ally — enter an ongoing war on the ally's side,
  ;; jumping the ladder straight to hostility with the aggressor (from
  ;; neutral or tense standing; deleting a level that does not hold is a
  ;; no-op, so both are cleared unconditionally)
  (:action back-ally
    :parameters (?x ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (allied ?x ?t)
                       (or (neutral ?x ?s) (tense ?x ?s)))
    :effect (and (hostile ?x ?s) (hostile ?s ?x)
                 (not (neutral ?x ?s)) (not (neutral ?s ?x))
                 (not (tense ?x ?s)) (not (tense ?s ?x))))

  ;; CAMEO 19: Fight — ground assault, needs a shared border, a funded war
  ;; chest, and either an unmobilized target or economic superiority
  ;; (deterrence); war is mutual, cuts talks, costs both sides, and
  ;; invasion breeds discontent in the target
  (:action attack
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (mobilized ?s) (adjacent ?s ?t)
                       (population-of ?p ?t)
                       (>= (economy ?s) 3)
                       (or (not (mobilized ?t))
                           (> (economy ?s) (economy ?t))))
    :effect (and (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (discontent ?p ?t)
                 (decrease (economy ?s) 2)
                 (decrease (economy ?t) 2)))

  ;; CAMEO 19: Fight — long-range strike, major powers only (no border
  ;; needed, higher price tag); same consequences and deterrence gate
  (:action strike
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (mobilized ?s) (major-power ?s)
                       (population-of ?p ?t) (not (= ?s ?t))
                       (>= (economy ?s) 4)
                       (or (not (mobilized ?t))
                           (> (economy ?s) (economy ?t))))
    :effect (and (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (discontent ?p ?t)
                 (decrease (economy ?s) 2)
                 (decrease (economy ?t) 2)))

  ;; CAMEO 19: Sustained offensive — grinding an ongoing war: cheaper for
  ;; the attacker than for the target, sows war-weariness; unaffordable
  ;; once the war chest empties, which is how wars burn out
  (:action offensive
    :parameters (?s ?t - country ?p - group)
    :precondition (and (in-conflict ?s ?t) (mobilized ?s)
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
  ;; (neutral or cooperative: friends broker too) re-opens talks under
  ;; hostility
  (:action mediate
    :parameters (?m ?s ?t - country)
    :precondition (and (hostile ?s ?t) (not (= ?s ?t))
                       (or (neutral ?m ?s) (cooperative ?m ?s))
                       (or (neutral ?m ?t) (cooperative ?m ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))

  ;; CAMEO 046: Mediate during open conflict — third party re-opens talks
  (:action mediate-conflict
    :parameters (?m ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (not (= ?s ?t))
                       (or (neutral ?m ?s) (cooperative ?m ?s))
                       (or (neutral ?m ?t) (cooperative ?m ?t)))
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

  ;; CAMEO 07: Provide aid — build cooperation; a material transfer, so a
  ;; patron can prop up an ally's war chest. The first transfer opens the
  ;; relationship (neutral -> cooperative); further transfers flow only
  ;; while the receiver is mobilized — sustained wartime patronage, but no
  ;; peacetime aid-spam (numeric effects exempt an action from the
  ;; no-vacuous-steps check, so unrestricted repetition would be
  ;; admissible padding)
  (:action provide-aid
    :parameters (?s ?t - country)
    :precondition (and (or (neutral ?s ?t)
                           (and (cooperative ?s ?t) (mobilized ?t)))
                       (>= (economy ?s) 1) (not (= ?s ?t)))
    :effect (and (aid ?s ?t)
                 (cooperative ?s ?t) (cooperative ?t ?s)
                 (not (neutral ?s ?t)) (not (neutral ?t ?s))
                 (decrease (economy ?s) 1)
                 (increase (economy ?t) 1)))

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
)
