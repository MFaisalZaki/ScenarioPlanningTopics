;; Toy geopolitics for cameo-toy v6:
;;   alden  — status-quo major power, borders borvia, economy 8
;;   borvia — revisionist middle power squeezed between the two, with a
;;            discontented population, economy 5; the only country that
;;            starts disputes
;;   cedra  — small state allied to alden, borders borvia, economy 3
;;
;; The economy levels are chosen so the gates bite:
;;   - cedra cannot afford war alone (mobilize drops it to 2, below the
;;     attack floor of 3) — unless a patron's aid tops it up first;
;;   - borvia can wage war, but a mobilized alden deters it (borvia can
;;     never out-economy alden), so borvia's wars on alden are surprise
;;     attacks or don't happen;
;;   - sanctions can strangle: two rounds on cedra (or a few on borvia)
;;     push the target below the mobilization floor — disarmed without a
;;     shot.
;;
;; All dyads start security-neutral (both directions — the domain keeps
;; relations symmetric by invariant); the alden-cedra patron-client pair
;; starts with standing trade ties (partners). Every country declares a
;; population group; only borvia's starts discontent.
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
    ;; postures, alliances and trade ties
    (revisionist borvia)
    (allied alden cedra) (allied cedra alden)
    (partners alden cedra) (partners cedra alden)
    ;; economies
    (= (economy alden) 8)
    (= (economy borvia) 5)
    (= (economy cedra) 3)
    ;; populations
    (population-of alden-pop alden)
    (population-of borvia-pop borvia)
    (population-of cedra-pop cedra)
    (discontent borvia-pop borvia)
  )

  (:goal (and ))
)
