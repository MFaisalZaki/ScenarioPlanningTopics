;; toy-launch: competitive product launches between firms.
;;
;; A deliberately tiny world, unrelated to geopolitics, that exists to
;; prove the engine is generic: the same implausibility families (bolt,
;; ladder_jump, thaw_from_nowhere, stutter, the dramaturgy pair) that
;; judge a war judge a price war, with nothing in polyscene changed.
;;
;; Firms are the principals. Market/PR moves are the actions. Market
;; share is the numeric resource — the engine's `capacity`, which is what
;; kick_when_down reads. Rivalries and partnerships are the standing
;; relations.
;;
;; The rivalry ladder is `feud -> pricewar`, and the two rungs are
;; MUTUALLY EXCLUSIVE: every move that opens one clears the other, so a
;; pair sits on exactly one rung at a time. The engine's upshift and
;; downshift derivations assume that single-valuedness.
;;
;; Two deliberate teaching cases:
;;   - `takeover` is the top rung and has NO relational precondition, so
;;     it can be launched cold — the engine's ladder_jump must price it;
;;   - `undercut` and `smear` are repeatable and non-vacuous, so the same
;;     move twice running is a real beat — the engine's stutter must
;;     price it.

(define (domain toy-launch)
  (:requirements :strips :typing :negative-preconditions :equality
                 :numeric-fluents)
  (:types firm)

  (:predicates
    (feud     ?a - firm ?b - firm)   ; open rivalry — the lower rung
    (pricewar ?a - firm ?b - firm)   ; open price war — the upper rung
    (allied   ?a - firm ?b - firm)   ; a standing partnership (symmetric)
    (talks    ?a - firm ?b - firm))  ; an open channel (symmetric)

  (:functions
    (share ?f - firm))               ; market share: the firm's own resource

  ;; ---- coercive moves, up the intensity ladder --------------------------

  ;; L1: poach staff. Costs the rival a point, opens no relation — the
  ;; cheapest move on the board, and the only coercive one that leaves
  ;; the ladder where it found it.
  (:action poach
    :parameters (?a - firm ?b - firm)
    :precondition (and (not (= ?a ?b)))
    :effect (and (decrease (share ?b) 1)))

  ;; L2: undercut on price. Opens a feud, clears any price war.
  (:action undercut
    :parameters (?a - firm ?b - firm)
    :precondition (and (not (= ?a ?b)))
    :effect (and (feud ?a ?b) (not (pricewar ?a ?b))
                 (decrease (share ?b) 1)))

  ;; L2: smear the rival in the trade press. Same rung as undercut, a
  ;; different road onto it.
  (:action smear
    :parameters (?a - firm ?b - firm)
    :precondition (and (not (= ?a ?b)))
    :effect (and (feud ?a ?b) (not (pricewar ?a ?b))
                 (decrease (share ?b) 1)))

  ;; L3: open a price war. Needs a standing feud, so it GROUNDS on an
  ;; earlier beat — this is the causal chain the engine rewards.
  (:action price_war
    :parameters (?a - firm ?b - firm)
    :precondition (and (not (= ?a ?b)) (feud ?a ?b))
    :effect (and (pricewar ?a ?b) (not (feud ?a ?b))
                 (decrease (share ?b) 1)))

  ;; L4: a hostile takeover bid. Deliberately precondition-free.
  (:action takeover
    :parameters (?a - firm ?b - firm)
    :precondition (and (not (= ?a ?b)))
    :effect (and (pricewar ?a ?b) (not (feud ?a ?b))
                 (decrease (share ?b) 2)))

  ;; ---- conciliatory moves ------------------------------------------------

  ;; A joint campaign: opens channels both ways and lifts both shares.
  (:action co_market
    :parameters (?a - firm ?b - firm)
    :precondition (and (not (= ?a ?b)))
    :effect (and (talks ?a ?b) (talks ?b ?a)
                 (increase (share ?a) 1) (increase (share ?b) 1)))

  ;; A formal partnership, both ways.
  (:action partner
    :parameters (?a - firm ?b - firm)
    :precondition (and (not (= ?a ?b)))
    :effect (and (allied ?a ?b) (allied ?b ?a)))
)
