;; cameo-toy v4: simplified geopolitical event domain loosely based on the
;; CAMEO event ontology (Conflict and Mediation Event Observations),
;; the coding scheme used for news-derived event data (e.g. GDELT/ICEWS).
;; Each action is tagged with the CAMEO top-level category it abstracts.
;;
;; Changes from v3, in order of realism impact:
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
;;   3. Strands INTERACT: sanctions and invasion sow discontent in the
;;      target's population; a leader facing protests can start a foreign
;;      dispute to rally the public (diversionary escalation).
;;
;; Escalation ladder per dyad:
;;   cooperative <- neutral <-> tense <-> hostile <-> in-conflict
;; (de-escalation steps require open talks; talks under hostility or
;; open conflict come from third-party mediation; open war cuts talks)
;;
;; Problem conventions:
;;   - initialise every dyad's relation in BOTH directions, equal
;;   - write (adjacent ...) and (allied ...) in both directions
;;   - declare one population group per country (sanctions and attacks
;;     need the target's population to exist)
;;
;; Still STRIPS + typing; negation only on equality, so it stays friendly
;; to simple grounders.

(define (domain cameo-toy)
  (:requirements :strips :typing :negative-preconditions :equality)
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

  ;; CAMEO 17: Coerce — impose sanctions; economic pain breeds discontent
  (:action impose-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (population-of ?p ?t))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)))

  ;; CAMEO 15: Exhibit force posture
  (:action mobilize
    :parameters (?a ?t - country)
    :precondition (and (hostile ?a ?t) (not (= ?a ?t)))
    :effect (mobilized ?a))

  ;; CAMEO 15: Back an ally — enter an ongoing war on the ally's side,
  ;; jumping the ladder straight to hostility with the aggressor
  (:action back-ally
    :parameters (?x ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (allied ?x ?t) (neutral ?x ?s))
    :effect (and (hostile ?x ?s) (hostile ?s ?x)
                 (not (neutral ?x ?s)) (not (neutral ?s ?x))))

  ;; CAMEO 19: Fight — ground assault, needs a shared border; war is
  ;; mutual, cuts talks, and invasion breeds discontent in the target
  (:action attack
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (mobilized ?s) (adjacent ?s ?t)
                       (population-of ?p ?t))
    :effect (and (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (discontent ?p ?t)))

  ;; CAMEO 19: Fight — long-range strike, major powers only (no border
  ;; needed); same consequences as attack
  (:action strike
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (mobilized ?s) (major-power ?s)
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (discontent ?p ?t)))

  ;; CAMEO 04: Consult — open talks
  (:action consult
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (not (= ?s ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))

  ;; CAMEO 045: Mediate — third party re-opens talks under hostility
  (:action mediate
    :parameters (?m ?s ?t - country)
    :precondition (and (hostile ?s ?t) (neutral ?m ?s) (neutral ?m ?t)
                       (not (= ?s ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))

  ;; CAMEO 046: Mediate during open conflict — third party re-opens talks
  (:action mediate-conflict
    :parameters (?m ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (neutral ?m ?s) (neutral ?m ?t)
                       (not (= ?s ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))

  ;; CAMEO 087: Ceasefire — de-escalate in-conflict -> hostile (requires talks)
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

  ;; CAMEO 07: Provide aid — build cooperation
  (:action provide-aid
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (= ?s ?t)))
    :effect (and (aid ?s ?t)
                 (cooperative ?s ?t) (cooperative ?t ?s)
                 (not (neutral ?s ?t)) (not (neutral ?t ?s))))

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
