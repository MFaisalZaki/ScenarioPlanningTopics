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

(:constants
 Lamp - item
 Dragon Genie - monster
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

(:action slay
  :parameters (?slayer - character ?target - monster ?l -place))
  :precondition (and (alive ?slayer) (alive ?target) (not (= ?slayer ?target)) (character-at ?slayer ?l) (character-at ?target ?l))
  :effect (not (alive ?target))
  :consenting (?slayer)
  :observing (forall (?other - character) (and (alive ?other) (character-at ?other ?l)))

(:action pillage
  :parameters (?pillager - character ?body - character ?item - item ?place - place)
  :precondition (and (alive ?pillager) (not (alive ?body)) (item-with ?item ?body) (character-at ?pillager ?place) (character-at ?body ?place))
  :effect (and (not (item-with ?item ?body)) (item-with ?item ?pillager)))
  :consenting (?pillager)
  :observing (forall (?other - character) (and (alive ?other) (character-at ?other ?place)))

(:action give
  :parameters (?giver - character ?receiver - character ?item - item ?place - place)
  :precondition (and (not (= ?giver ?receiver)) (alive ?giver) (alive ?receiver) (item-with ?item ?giver) (character-at ?giver ?place) (character-at ?receiver ?place))
  :effect (and (not (item-with ?item ?giver)) (item-with ?item ?receiver)))
  :consenting (?giver)
  :observing (forall (?other - character) (and (alive ?other) (character-at ?other ?place)))

(:action summon_genie
  :parameters (?c - character, place : place)
  :precondition (and (alive ?c) (character-at ?c ?place) (item-with Lamp ?c) (character-inside Genie Lamp))
  :effect (and (not (character-inside Genie Lamp)) (character-at Genie ?place) (master ?c Genie))
  :consenting (?c)
  :observing (forall (?other - character) (and (alive ?other) (character-at ?other ?place))))

(:action love_spell
  :parameters (?beloved - character ?lover - character)
  :precondition (and (alive ?beloved) (alive ?lover) (not (= ?beloved ?lover)) (loves ?lover ?beloved) (master ?lover Genie)) 
  :effect (and (loves ?beloved ?lover))
  :consenting (?lover)
  :observing (forall (?other - character) (or (= ?beloved ?other) (= ?lover ?other) (= Genie ?other)))
  )

(:action marry
  :parameters (?c1 ?c2 - character ?l - location)
  :precondition (and (alive ?c1) (alive ?c2) (not (= ?c1 ?c2)) (loves ?c1 ?c2) (loves ?c2 ?c1) (character-at ?c1 ?l) (character-at ?c2 ?l))
  :effect (and (spouse ?c1 ?c2) (spouse ?c2 ?c1))
  :consenting (?c1 ?c2)
  :observing (forall (?other - character) (and (alive ?other) (character-at ?other ?l))))

(:action fall_in_love
  :parameters (?lover - human ?beloved - human ?place - place)
  :precondition (and (not (= ?lover ?beloved)) (alive ?lover) (alive ?beloved) (character-at ?lover ?place) (character-at ?beloved ?place) (not (loves ?lover ?beloved)) (not (loves ?beloved ?lover)))
  :effect(and (loves  ?lover ?beloved))
  :consenting ()
  :observing (forall (?other - character) (or (= ?beloved ?other) (= ?lover ?other)))
  )



(:action template
  :parameters ()
  :precondition (and )
  :effect()
  :consenting ()
  :observing ())


)