;; A four-layer diamond: a -> {b,c} -> {d,e} -> {f,g} -> h.
;; Exactly eight walks reach h, each exactly four beats long, so the
;; whole telling pool is knowable by hand: one seed telling plus, for a
;; prefix pinned at beat 1, exactly three other walks; for a prefix
;; pinned at beat 3, none at all.

(define (problem hops-walk)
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
  (:goal (at h)))
