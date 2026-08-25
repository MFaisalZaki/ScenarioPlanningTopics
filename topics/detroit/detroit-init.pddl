;; The instance: Detroit, early November 2038, before any wall comes down.
;;
;; Kara at Todd's house, Connor downtown with a scene to work, Markus
;; downtown on an errand, North already in Jericho (she needs no
;; location: her one beat travels the androids' own network). The
;; public reads androids the way it has been taught to: hostile.
;;
;; NO GOAL, as in every topic here: what a telling is for belongs to
;; the scenario planner. The playable/1 menu (detroit-facts.lp, or the
;; driver's --hero) says whose stories may be told; the election rule
;; in detroit.lp picks one per telling.
(define (problem november-2038) (:domain detroit)

 (:objects
    connor markus kara north  - android
    hank todd                 - human
    alice                     - child
    the-authorities           - state
    hostile uneasy sympathetic - band
    todds-house downtown jericho the-plaza cyberlife-tower the-border
                              - place)

 (:init
    ;; who is who
    (detective connor) (leader markus) (runaway kara) (zealot north)
    (partner hank) (brute todd) (little-one alice)

    ;; where everyone stands
    (at kara todds-house)
    (at connor downtown)
    (at markus downtown)
    (at north jericho)
    (alive connor) (alive markus) (alive kara) (alive north)

    ;; what is where
    (danger-here todds-house)
    (crime-scene downtown)
    (broadcast-here downtown)
    (plaza-here the-plaza)
    (the-tower cyberlife-tower)
    (border-here the-border)

    ;; the streets
    (route todds-house downtown) (route downtown todds-house)
    (route downtown jericho)     (route jericho downtown)
    (route downtown the-plaza)   (route the-plaza downtown)
    (route downtown cyberlife-tower) (route cyberlife-tower downtown)
    (route downtown the-border)  (route the-border downtown)
    (route jericho the-plaza)    (route the-plaza jericho)

    ;; the ladder: the city starts against them, and it takes the
    ;; movement's whole conduct to climb it
    (opinion hostile)
    (coldest hostile) (warmest sympathetic)
    (opinion-up hostile uneasy) (opinion-up uneasy sympathetic)
    (opinion-down sympathetic uneasy) (opinion-down uneasy hostile))

 ;; grammar's required minimum; it constrains nothing
 (:goal (and))

 ;; ------------------------------------------------------------------
 ;; THE TERMINAL LINES (the endingNeed table in detroit-facts.lp):
 ;;
 ;;   @done (freedom-won)        the movement wins — the song or the storm
 ;;   @done (safe alice)         Kara carries Alice across the line
 ;;   @fail (movement-crushed)   the crackdown, or a movement beheaded
 ;;   @fail (taken kara)         the highway, or the checkpoint
 ;;
 ;; The lines disjoin, and a telling closes FRESHLY on one (the craft
 ;; pack's fresh-close law) — so a Markus telling may run past Kara's
 ;; capture to its own ending, exactly as the game's chapters do.
 ;;
 ;; The want/need frame grades the CITY, not the elected hero:
 ;; want = freedom-won, need = a sympathetic public. Sweet is the
 ;; song; hollow is the storm (freedom, and a city afraid of you);
 ;; tragic is the crackdown. A Kara telling that closes (safe alice)
 ;; under a crushed revolution reads tragic in the large — which is
 ;; the honest reading: she got out of THAT Detroit.
)
