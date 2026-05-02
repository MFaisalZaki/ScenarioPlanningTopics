;Header and description

(define (domain space)

;remove requirements that are not needed
(:requirements :typing :strips :equality)

(:types
 character character_status relationship_status land_status place - object
 ship landform - place
)

; un-comment following line if constants are needed
(:constants 
 ; define characters
 zoe lizard - character
 sship - ship
 cave - place
 surface - landform
 safeland dangerous uninhabitable - land_status
 healthy stunned dead - character_status
 like dislike neutral - relationship_status
)

(:predicates
 (path ?first ?second - place)
 (place-status ?place - place ?status - land_status)
 (character-status ?c - character ?s - character_status)
 (captain ?c - character ?s - place)
 (guardian ?c - character ?p - landform)
 (at ?c - character ?p - place)
 (safe ?c - character)
 (fighting ?c1 - character ?c2 - character)
 (relationship ?c1 - character ?c2 - character ?s - relationship_status)
)

(:functions
  (character-utility ?c - character)
)

;define actions here

(:action teleport-from-ship
  :parameters (?character - character ?from - ship ?to - landform)
  :precondition (and 
    (not (= ?from ?to)) 
    (captain ?character ?from) 
    (character-status ?character healthy) 
    (at ?character ?from)
  )
  :effect(and 
    (at ?character ?to) 
    (not (at ?character ?from))
    ; (forall (?c - character) (when (and (or (at ?c ?to) (at ?c ?from) (guardian ?c ?to)) (not (character-status ?c dead))) (and (believes ?c (at ?character ?to)) (not (believes ?c (not (at ?character ?from)))))) )
  )
  :consenting (?character)
  :observing (forall (?c - character) (and (or (at ?c ?to) (at ?c ?from) (guardian ?c ?to)) (not (character-status ?c dead))))
)

(:action teleport-to-ship
  :parameters (?character - character ?from - landform ?to - ship)
  :precondition (and 
    (not (= ?from ?to)) 
    (captain ?character ?from) 
    (character-status ?character healthy) 
    (at ?character ?from)
  )
  :effect(and 
    (at ?character ?to) 
    (not (at ?character ?from))
  )
  :consenting (?character)
  :observing (forall (?c - character) (and (or (at ?c ?to) (at ?c ?from)) (not (character-status ?c dead))))
)

(:action walk
  :parameters (?character - character ?from - place ?to - place)
  :precondition (and 
    (path ?from ?to) 
    (character-status ?character healthy) 
    (at ?character ?from)
  )
  :effect(and 
    (at ?character ?to) 
    (not (at ?character ?from))
  )
  :consenting (?character)
  :observing (forall (?c - character) (and (or (at ?c ?to) (at ?c ?from)) (not (character-status ?c dead))))
)

(:action attack
  :parameters (?attacker - character ?victim - character ?place - place)
  :precondition (and 
    (not (= ?attacker ?victim)) 
    (character-status ?attacker healthy) 
    (character-status ?victim healthy) 
    (at ?attacker ?place) 
    (at ?victim ?place) 
    (not (fighting ?attacker ?victim))
  )
  :effect(and 
    (fighting ?attacker ?victim) 
    (fighting ?victim ?attacker) 
    (relationship ?attacker ?victim dislike) 
    (relationship ?victim ?attacker dislike)
  )
  :consenting (?attacker)
  :observing (forall (?c - character) (and (at ?c ?place) (not (character-status ?c dead))))
)

(:action stun
  :parameters (?stunner - character ?victim - character ?place - place)
  :precondition (and
    (character-status ?stunner healthy)
    (character-status ?victim healthy)
    (at ?stunner ?place)
    (at ?victim ?place)
    (fighting ?stunner ?victim)
  )
  :effect (and
    (character-status ?victim stunned)
    (not (character-status ?victim healthy))
  )
  :consenting (?stunner)
  :observing (forall (?c - character) (and (at ?c ?place) (not (character-status ?c dead))))
)

(:action kill
  :parameters (?killer - character ?victim - character ?place - place)
  :precondition (and
    (character-status ?killer healthy)
    (not (character-status ?victim dead))
    (at ?killer ?place)
    (at ?victim ?place)
    (fighting ?killer ?victim)
  )
  :effect (and
    (character-status ?victim dead)
    (not (character-status ?victim healthy))
    (not (character-status ?victim stunned))
  )
  :consenting (?killer)
  :observing (forall (?c - character) (and (at ?c ?place) (not (character-status ?c dead))))
)

(:action break-free
  :parameters (?character - character ?place - place)
  :precondition (and
    (character-status ?character stunned)
    (at ?character ?place)
  )
  :effect (and
    (character-status ?character healthy)
    (not (character-status ?character stunned))
  )
  :consenting (?character)
  :observing (forall (?c - character) (and (at ?c ?place) (not (character-status ?c dead))))
)

(:action make-peace
  :parameters (?peacemaker - character ?other - character ?place - place)
  :precondition (and 
    (not (= ?peacemaker ?other)) 
    (character-status ?peacemaker healthy) 
    (not (character-status ?other dead)) 
    (at ?peacemaker ?place) 
    (at ?other ?place) 
    (not (fighting ?peacemaker ?other))
  )
  :effect(and 
    (relationship ?peacemaker ?other like)
    (relationship ?other ?peacemaker like)
  )
  :consenting (?peacemaker ?other)
  :observing (forall (?c - character) (and (at ?c ?place) (not (character-status ?c dead))))
)

(:action begin-erupt
  :parameters (?place - landform)
  :precondition (and (place-status ?place safeland))
  :effect (and
    (place-status ?place dangerous)
    (not (place-status ?place safeland))
  )
  :consenting ()
  :observing (forall (?c - character) (and (at ?c ?place) (not (character-status ?c dead))))
)

(:action erupt
  :parameters (?place - landform)
  :precondition (and (place-status ?place dangerous))
  :effect (and
    (place-status ?place uninhabitable)
    (not (place-status ?place dangerous))
  )
  :consenting ()
  :observing ()
)

(:trigger see-place-status
  :parameters (?character - character ?place - place ?status - land_status)
  :precondition (and
      (not (character-status ?character dead))
      (at ?character ?place)
      (place-status ?place ?status)
      (believes ?character (not (place-status ?place ?status)))
    )
  :effect (and 
    (believes ?character (place-status ?place ?status))
  )
)

(:trigger see-character-status
  :parameters (?character - character ?other - character ?status - character_status ?place - place)
  :precondition (and
      (not (character-status ?character dead))
      (at ?character ?place)
      (at ?other ?place)
      (character-status ?other ?status)
      (believes ?character (not (character-status ?other ?status)))
    )
  :effect (and 
    (believes ?character (character-status ?other ?status))
  )
)

(:trigger die
  :parameters (?character - character ?place - landform)
  :precondition (and
      (not (character-status ?character dead))
      (at ?character ?place)
      (place-status ?place uninhabitable)
    )
  :effect (and
    (character-status ?character dead)
    (not (character-status ?character healthy))
    (not (character-status ?character stunned))
  )
)

(:trigger see-at
  :parameters (?character - character ?other - character ?place - place)
  :precondition (and
      (not (character-status ?character dead))
      (at ?character ?place)
      (at ?other ?place)
      (believes ?character (not (at ?other ?place)))
    )
  :effect (and 
    (believes ?character (at ?other ?place))
  )
)

(:trigger see-not-at
  :parameters (?character - character ?other - character ?place - place)
  :precondition (and
      (not (character-status ?character dead))
      (at ?character ?place)
      (not (at ?other ?place))
      (believes ?character (at ?other ?place))
    )
  :effect (and 
    (believes ?character (not (at ?other ?place)))
  )
)

(:trigger character-safe-update
  :parameters (?character - character ?place - place)
  :precondition (and
      (not (character-status ?character dead))
      (at ?character ?place)
      (place-status ?place safeland)
      (not (safe ?character))
  )
  :effect (and 
    (safe ?character)
  )
)

(:trigger unsafe
  :parameters (?character - character ?place - place)
  :precondition (and
      (at ?character ?place)
      (not (place-status ?place safeland))
      (safe ?character)
  )
  :effect (and 
    (not (safe ?character))
  )
)

(:trigger end-fight
  :parameters (?character - character ?other - character ?l - place)
  :precondition (and
      (fighting ?character ?other)
      (or
        (not (character-status ?character healthy))
        (not (character-status ?other healthy))
        (and (at ?character ?l) (not (at ?other ?l))))
  )
  :effect (and
      (not (fighting ?character ?other))
  )
)

(:trigger anger-guardian
  :parameters (?character - character ?guardian - character ?place - landform)
  :precondition (and
   (not (= ?character ?guardian))
   (not (guardian ?character ?place))
   (not (character-status ?character dead))
   (at ?character ?place)
   (guardian ?guardian ?place)
   (not (character-status ?character dead))
   (relationship ?character ?guardian neutral)
  )
  :effect (and 
   (relationship ?character ?guardian dislike)
   (relationship ?guardian ?character dislike)
  )
)

(:trigger end-relationship
  :parameters (?character - character ?other - character)
  :precondition (and
      (character-status ?character dead)
      (not (relationship ?character ?other neutral))
  )
  :effect (and 
    (relationship ?character ?other neutral)
  )
)

(:utility zoe-utility
 :parameters()
 :precondition()
 :effect( and 
 (when (character-status zoe dead) (assign (character-utility zoe) 0))
 (when (character-status zoe healthy) (increase (character-utility zoe) 1))
 (when (safe zoe) (increase (character-utility zoe) 1))
;  (forall (?c - character) (when (relationship zoe ?c like) (increase (character-utility zoe) 1)))
 )
)

(:utility lizard-utility
 :parameters()
 :precondition()
 :effect( and 
 (when (character-status lizard dead) (assign (character-utility lizard) 0))
 (when (character-status lizard healthy) (increase (character-utility lizard) 1))
 (when (safe lizard) (increase (character-utility lizard) 1))
;  (forall (?c - character) (when (relationship lizard ?c like) (increase (character-utility lizard) 1)))
 )
 )


)