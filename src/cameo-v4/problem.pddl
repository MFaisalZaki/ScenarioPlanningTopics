;; Toy geopolitics for cameo-toy v4:
;;   alden  — status-quo major power, borders borvia
;;   borvia — revisionist middle power squeezed between the two, with a
;;            discontented population; the only country that starts disputes
;;   cedra  — small state allied to alden, borders borvia
;;
;; All dyads start neutral (both directions — the domain keeps relations
;; symmetric by invariant). Every country declares a population group;
;; only borvia's starts discontent.
;;
;; NOTE on the goal: state projection has no goal — trajectories just run to
;; the horizon. PDDL requires a :goal, so it is left trivially empty.

(define (problem cameo-toy-p1)
  (:domain cameo-toy)
  (:objects
    alden borvia cedra - country
    alden-pop borvia-pop cedra-pop - group)

  (:init
    ;; all dyads start neutral, both directions
    (neutral alden borvia) (neutral borvia alden)
    (neutral alden cedra)  (neutral cedra alden)
    (neutral borvia cedra) (neutral cedra borvia)
    ;; geography and power
    (adjacent alden borvia) (adjacent borvia alden)
    (adjacent borvia cedra) (adjacent cedra borvia)
    (major-power alden)
    ;; postures and alliances
    (revisionist borvia)
    (allied alden cedra) (allied cedra alden)
    ;; populations
    (population-of alden-pop alden)
    (population-of borvia-pop borvia)
    (population-of cedra-pop cedra)
    (discontent borvia-pop borvia)
  )

  (:goal (and ))
)
