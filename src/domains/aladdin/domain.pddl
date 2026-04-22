;Header and description

(define (domain aladdin_sabre)

;remove requirements that are not needed
(:requirements :strips :fluents :typing)

(:types
 location character item
 place - location
 human monster - character
)

(:predicates
 
 (alive ?c - character)
 (afraid ?c - character)
 (happy ?c - character)
 
 (path   ?from ?to - place)
 (loves  ?c1 ?c2 - character)
 (spouse ?c1 ?c2 - character)
 (fears  ?c1 ?c2 - character)
 (master ?c1 ?c2 - character)
 
 (character-at ?c - character ?p - place)
 (character-inside ?c - character ?i - item)
 (item-at   ?i - item ?p - place)
 (item-with ?i - item ?c - character)
 
 (task-kill  ?worker ?requester - character ?target - monster)
 (task-love  ?worker ?requester - character ?target - character)
 (task-bring ?worker ?requester - character ?item   - item)
)


(:functions
 (tasks ?c - character)
)

(:action travel
  :parameters (?c - character ?from ?to - place)
  :precondition (and (character-at ?c ?from) (path ?from ?to) (alive ?c) (not (= ?from ?to)))
  :effect (and (character-at ?c ?to) (not (character-at ?c ?from)))
  :consenting (?c)
  :observing (forall (?other - character) (and (alive ?other) (or (character-at ?other ?from) (character-at ?other ?to)))))




)