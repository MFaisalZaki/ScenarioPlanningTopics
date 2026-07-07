;; cameo-toy: simplified geopolitical event domain loosely based on the
;; CAMEO event ontology (Conflict and Mediation Event Observations),
;; the coding scheme used for news-derived event data (e.g. GDELT/ICEWS).
;; Each action is tagged with the CAMEO top-level category it abstracts.
;;
;; Pure STRIPS + typing (no negative preconditions), so it translates
;; cleanly with `plasp translate`.
;;
;; Relations are DIRECTED (source -> target), matching CAMEO's
;; source-actor/target-actor structure. Escalation ladder per dyad:
;;   cooperative <- neutral <-> tense <-> hostile <-> in-conflict
;; (de-escalation steps require open talks; talks under hostility or
;; open conflict come from third-party mediation)

(define (domain cameo-toy)
  (:requirements :strips :typing :numeric-fluents :negative-preconditions :equality)
  (:types country group)

  (:predicates
    ;; dyadic relation levels (mutually exclusive by construction)
    (cooperative ?s - country ?t - country)
    (neutral     ?s - country ?t - country)
    (tense       ?s - country ?t - country)
    (hostile     ?s - country ?t - country)
    (in-conflict ?s - country ?t - country)
    ;; diplomatic / material state
    (talks       ?s - country ?t - country)
    (sanctions   ?s - country ?t - country)
    (aid         ?s - country ?t - country)
    (mobilized   ?a - country)
    ;; domestic strand
    (population-of ?p - group ?g - country)  ; static
    (discontent  ?p - group ?g - country)
    (protesting  ?p - group ?g - country)
    (repressed   ?p - group ?g - country)
    (reformed    ?g - country))
  

  ;; CAMEO 10: Demand — relations sour
  (:action demand
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (not (neutral ?s ?t))))

  ;; CAMEO 13: Threaten — escalation
  (:action threaten
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (not (tense ?s ?t)) (not (talks ?s ?t))))

  ;; CAMEO 17: Coerce — impose sanctions
  (:action impose-sanctions
    :parameters (?s ?t - country)
    :precondition (and (hostile ?s ?t) (not (= ?s ?t)))
    :effect (sanctions ?s ?t))

  ;; CAMEO 15: Exhibit force posture
  (:action mobilize
    :parameters (?a ?t - country)
    :precondition (and (hostile ?a ?t) (not (= ?a ?t)))
    :effect (mobilized ?a))

  ;; CAMEO 19: Fight
  (:action attack
    :parameters (?s ?t - country)
    :precondition (and (hostile ?s ?t) (mobilized ?s) (not (= ?s ?t)))
    :effect (and (in-conflict ?s ?t) (not (hostile ?s ?t))))

  ;; CAMEO 04: Consult — open talks
  (:action consult
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (not (= ?s ?t)))
    :effect (talks ?s ?t))

  ;; CAMEO 045: Mediate — third party re-opens talks under hostility
  (:action mediate
    :parameters (?m ?s ?t - country)
    :precondition (and (hostile ?s ?t) (neutral ?m ?s) (neutral ?m ?t) (not (= ?s ?t)))
    :effect (talks ?s ?t))

  ;; CAMEO 046: Mediate during open conflict — third party re-opens talks
  (:action mediate-conflict
    :parameters (?m ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (neutral ?m ?s) (neutral ?m ?t) (not (= ?s ?t)))
    :effect (talks ?s ?t))

  ;; CAMEO 087: Ceasefire — de-escalate in-conflict -> hostile (requires talks)
  (:action ceasefire
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (not (in-conflict ?s ?t))))

  ;; CAMEO 05: Engage in diplomatic cooperation — de-escalate tense -> neutral
  (:action negotiate
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (neutral ?s ?t) (not (tense ?s ?t))))

  ;; CAMEO 08: Yield — de-escalate hostile -> tense (requires talks)
  (:action deescalate
    :parameters (?s ?t - country)
    :precondition (and (hostile ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (not (hostile ?s ?t))))

  ;; CAMEO 07: Provide aid — build cooperation
  (:action provide-aid
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (= ?s ?t)))
    :effect (and (aid ?s ?t) (cooperative ?s ?t) (not (neutral ?s ?t))))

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

  ;; CAMEO 11: Disapprove — repression sours foreign relations
  (:action condemn
    :parameters (?s ?g - country ?p - group)
    :precondition (and (repressed ?p ?g) (neutral ?s ?g))
    :effect (and (tense ?s ?g) (not (neutral ?s ?g))))
)
