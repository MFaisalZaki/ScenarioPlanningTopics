;; Synthetic gate fixture for tests/test_calibration.py: two equal peers
;; (peera, peerb — economy 6, peera already mobilized) and a minnow
;; (economy 3, mobilized), wired hostile/adjacent so the attack and
;; mobilize gates can be probed directly. Pure mechanics, no real-world
;; claim.

(define (problem mini-gate)
  (:domain cameo-toy)
  (:objects
    peera peerb minnow - country
    peera-pop peerb-pop minnow-pop - group)

  (:init
    (hostile peera peerb) (hostile peerb peera)
    (hostile minnow peerb) (hostile peerb minnow)
    (neutral peera minnow) (neutral minnow peera)
    ;; hostile-yet-coupled peers (a US-China-shaped pair): lets the
    ;; harness pin that war severs trade ties
    (partners peera peerb) (partners peerb peera)
    (adjacent peera peerb) (adjacent peerb peera)
    (adjacent minnow peerb) (adjacent peerb minnow)
    (mobilized peera)
    (mobilized minnow)
    (= (economy peera) 6)
    (= (economy peerb) 6)
    (= (economy minnow) 3)
    (population-of peera-pop peera)
    (population-of peerb-pop peerb)
    (population-of minnow-pop minnow)
  )

  (:goal (and ))
)
