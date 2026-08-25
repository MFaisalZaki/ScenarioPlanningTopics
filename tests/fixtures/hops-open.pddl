;; The hops diamond with the goal left open: for tests whose closing
;; condition is the topic's own (fate lines evaluated at the close),
;; not the task's. Walks may stop anywhere the fates allow.

(define (problem hops-open)
  (:domain hops)
  (:objects a b c d e f g h - loc)
  (:init
    (at a)
    (edge a b) (edge a c)
    (edge b d) (edge b e)
    (edge c d) (edge c e)
    (edge d f) (edge d g)
    (edge e f) (edge e g)
    (edge f h) (edge g h))
  (:goal (and)))
