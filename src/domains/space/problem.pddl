(define (problem v1) (:domain space)
(:objects 
)

(:init
(path surface cave) (path cave surface)
; (place-status sship safeland) (place-status cave safeland) (place-status surface safeland)
; (captain zoe sship)
; (character-status zoe healthy)
; (guardian lizard surface)
; (character-status lizard healthy)
; (at lizard cave)
(believes zoe (not (guardian lizard surface)))
(believes lizard (guardian lizard surface))
)

(:goal (and
    
))

)
