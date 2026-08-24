;; hops -- a minimal test world for engine-level behavior tests.
;;
;; A walk over a small layered graph: every step offers a fork, every
;; walk to the goal is exactly four beats. Small enough that a full
;; enumeration of its tellings takes milliseconds, which is what makes
;; it usable inside a TDD loop; it carries no game vocabulary at all.

(define (domain hops)
  (:requirements :strips :typing)
  (:types loc)
  (:predicates
    (at ?l - loc)
    (edge ?a ?b - loc))

  (:action move
    :parameters (?from ?to - loc)
    :precondition (and (at ?from) (edge ?from ?to))
    :effect (and (not (at ?from)) (at ?to))))
