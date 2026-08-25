;; The instance: the harbour on an ordinary morning.
;;
;; Scrap at her moorings, Barnacle mid-crossing out on the seaway (he
;; is the ferry; that is where ferries are), Sleek polished and idle at
;; the yacht berth. No notice on the board yet, no weather to speak of.
;; What breaks this — the regatta, or the norther — is the telling's
;; first real business, and the craft pack's spine rules price a story
;; that opens on the break instead of on the life it breaks.
;;
;; There is NO GOAL, deliberately, exactly as in the wine-dark
;; instance: what a telling is FOR belongs to the scenario planner —
;; Scrap's want and need are motive facts in fable-facts.lp, and the
;; terminal lines below are the endingNeed table the closing law reads.
(define (problem an-ordinary-morning) (:domain fable)

 (:objects
    scrap             - tug
    barnacle          - ferry
    sleek             - yacht
    the-norther the-tide - weather
    harbour open-water - place)

 (:init
    (at scrap harbour)
    (at barnacle open-water)
    (at sleek harbour)

    (home-port harbour)
    (seaway open-water)
    (fairway harbour open-water)
    (fairway open-water harbour)

    (gale the-norther)
    (sets the-tide)

    ;; Sleek and Scrap have history: the taunt is not a bolt from
    ;; a stranger, it is the same argument they always have
    (rival sleek))

 ;; grammar's required minimum; it constrains nothing
 (:goal (and))

 ;; ------------------------------------------------------------------
 ;; THE TERMINAL LINES (the endingNeed table in fable-facts.lp):
 ;;
 ;;   @done (cup-won)     the cup, however it was got
 ;;   @done (trusted)     wanted here — the harbour knows her worth
 ;;   @fail (wrecked)     on the sands, in the weather, finished
 ;;
 ;; Which QUADRANT a close sits in (sweet, bittersweet, hollow,
 ;; tragic) is not a line — it is the pack's resolution axis, read off
 ;; want (cup-won) against need (trusted) at whatever line closed.
)
