;; Two rival-adjacent states (alden, borvia), one potential mediator (cedra),
;; and a discontented population inside borvia.
;;
;; NOTE on the goal: state projection has no goal — trajectories just run to
;; the horizon. PDDL requires a :goal, so we use a static fact that already
;; holds in the initial state (i.e. trivially satisfied). Drop or ignore the
;; goal constraint in your ASP encoding.

(define (problem cameo-toy-p1)
  (:domain cameo-toy)
  (:objects
    alden borvia cedra - country
    borvia-pop - group)

  (:init
    ;; all directed dyads start neutral
    (neutral alden borvia) (neutral borvia alden)
    (neutral alden cedra)  (neutral cedra alden)
    (neutral borvia cedra) (neutral cedra borvia)
    ;; domestic situation in borvia
    (population-of borvia-pop borvia)
    (discontent borvia-pop borvia)
  )


  (:goal (and )
    ; (and 
    ;   (exists (?s - country ?t - country) (and (not (= ?s ?t)) (tense ?s ?t))) 
    ;   (exists (?s - country ?t - country) (and (not (= ?s ?t)) (cooperative ?s ?t))) 
    ;   (exists (?s - country ?t - country) (and (not (= ?s ?t)) (hostile ?s ?t))) 
    ;   (exists (?s - country ?t - country) (and (not (= ?s ?t)) (in-conflict ?s ?t))) 
    ; )
  )
)