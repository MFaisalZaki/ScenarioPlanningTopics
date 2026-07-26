;; macrofin: a macro-financial crisis, as a contest between a sovereign
;; and the funding market.
;;
;; The second full-size topic. Where the cameo topic reads a week of news
;; and tells a story about states, this one reads a panel of financial
;; conditions and tells a story about an economy under funding pressure —
;; who lends to it, who stops, who backstops, and where its market access
;; stands at the close.
;;
;; PRINCIPALS are of two kinds. Countries carry the domestic financial
;; state and act through their authorities (treasury and central bank,
;; deliberately consolidated into one actor for the first cut).
;; Institutions are the non-state principals whose moves the record shows
;; as first-class events: `creditors`, the funding market, and `imf`, the
;; program provider. Both kinds are `agent` in the encoding — the market
;; must be able to hold the opposition role, and it cannot do that as a
;; state variable.
;;
;; THREE LADDERS, each single-valued (every move onto a rung clears the
;; rung it came from — the engine's upshift/downshift derivations assume
;; that):
;;
;;   confidence, per (lender, country) — the DYADIC ladder, the engine's
;;     stanceAt:  funding-open -> wary -> shut-out -> in-default
;;   condition, per country — the domestic strand:
;;     calm <-> boom -> strained -> in-crisis -> resolved
;;   fiscal space, per country — what a rescue can be paid out of:
;;     space-ample -> space-tight -> space-exhausted
;;
;; ONE NUMBER, `buffer`: reserves plus bank capital, the defensive
;; resource. It is the engine's `capacity`. Defending a peg burns it,
;; liquidity support and recapitalization spend it, swap lines and IMF
;; programs refill it. Everything else that could have been a number is a
;; ladder instead — the cameo topic's lesson, taken deliberately: the
;; compiler cannot mix two fluents in one numeric comparison, so a world
;; that wants five numbers compared against each other cannot be written.
;; Rungs can be compared; numbers mostly cannot.
;;
;; ACTION CLASSES come from three real taxonomies, tagged below:
;;   [iMaPP]  the macroprudential instruments, collapsed from IMF
;;            iMaPP's 17 into the four families that move differently
;;            here (capital, borrower-based, liquidity, FX)
;;   [CB]     central-bank action types: policy rate, FX intervention,
;;            lender-of-last-resort, swap lines
;;   [LV]     the Laeven-Valencia systemic-crisis response taxonomy:
;;            liquidity support, blanket guarantees, deposit freezes,
;;            recapitalization, nationalization, restructuring; plus
;;            their currency-crisis and sovereign-debt-crisis strands
;;
;; The coercive ladder tops out at 4 (`default-on-debt`, `cut-off`) — the
;; engine reads the maximum intensity as the top rung and prices a
;; top-rung move with no prelude as a ladder_jump.

(define (domain macrofin)
  (:requirements :strips :typing :negative-preconditions :equality
                 :numeric-fluents)
  (:types country institution)

  (:predicates
    ;; ---- the confidence ladder: what market access looks like ----------
    (funding-open ?l - institution ?c - country)  ; lends freely
    (wary         ?l - institution ?c - country)  ; spreads out, tenor short
    (shut-out     ?l - institution ?c - country)  ; sudden stop: no access
    (in-default   ?l - institution ?c - country)  ; the credit event

    ;; ---- the domestic condition ladder ---------------------------------
    (calm      ?c - country)
    (boom      ?c - country)   ; the credit gap is open
    (strained  ?c - country)
    (in-crisis ?c - country)
    (resolved  ?c - country)

    ;; ---- the fiscal space ladder ---------------------------------------
    (space-ample     ?c - country)
    (space-tight     ?c - country)
    (space-exhausted ?c - country)

    ;; ---- standing ties -------------------------------------------------
    (exposed   ?a - country ?b - country)   ; a's banks hold claims on b
    (partners  ?a - country ?b - country)   ; a standing financial partnership
    (swap-line ?a - country ?b - country)   ; a standing swap facility
    (pegged    ?c - country ?a - country)   ; c pegs its currency to a's
    (program   ?i - institution ?c - country)  ; an IMF program in force

    ;; ---- standing marks ------------------------------------------------
    (anchor       ?a - country)  ; issues the reserve currency
    (open-account ?c - country)  ; free capital mobility (the trilemma leg)
    (fx-debt      ?c - country)  ; borrows in someone else's currency
    (controls     ?c - country)  ; capital controls in force
    (guaranteed   ?c - country)  ; a blanket deposit guarantee stands
    (frozen       ?c - country)  ; deposits frozen / bank holiday
    (nationalized ?c - country)
    (recapitalized ?c - country)
    (restructured ?c - country)
    (devalued     ?c - country)
    (tightened-money ?c - country)  ; the policy rate was raised and held
    (eased-money  ?c - country)
    (tight-capital   ?c - country)  ; [iMaPP] CCB / conservation / capital
    (tight-borrower  ?c - country)  ; [iMaPP] LTV / DSTI / loan limits
    (tight-liquidity ?c - country)  ; [iMaPP] LCR / reserve requirements
    (tight-fx        ?c - country)  ; [iMaPP] FX exposure limits
    (adjustment-demanded ?i - institution ?c - country)  ; conditionality

    ;; which institutions run conditionality programmes at all. The
    ;; funding market is an institution and a principal, but it does not
    ;; write letters of intent — without this the solver had the market
    ;; itself "agreeing a program with Spain, conditions attached",
    ;; which is not a thing that happens.
    (program-provider ?i - institution))

  (:functions
    (buffer ?c - country)   ; reserves + bank capital: the country's own resource

    ;; named thresholds, valued in Python and inlined before compilation
    ;; (MacrofinTopic.DOCTRINE). The upstream compiler will not mix two
    ;; fluents on one side of a numeric comparison, so `(>= (buffer ?c)
    ;; (defence-floor))` cannot be written as a fluent-to-fluent test;
    ;; the names live here where they are read, the values live where
    ;; they are tuned. Documented as a seam, not hidden.
    (defence-floor)     ; the reserves an FX defence needs to be worth mounting
    (support-floor)     ; what lender-of-last-resort support needs on hand
    (recap-floor)       ; the capital a public recapitalization needs
    (rescue-floor)      ; what a peer needs before it can lend to anyone
    (honour-floor)      ; what paying a maturity through a squeeze costs
    (default-ceiling)   ; at or below this, the debt cannot be serviced
    (defence-cost)      ; what an FX defence burns
    (support-cost)      ; what liquidity support costs
    (recap-cost)        ; what a recapitalization costs
    (repricing-cost)    ; what wider spreads cost per beat
    (swap-relief)       ; what a swap line puts back
    (program-relief)    ; what an IMF program puts back
    (bilateral-relief)  ; what a peer's bilateral line puts back
  )

  ;; ======================================================================
  ;; THE MARKET'S COERCIVE REGISTER — the antagonist's moves.
  ;;
  ;; These have to be first-class beats, not consequences of state. A run
  ;; is adversarial: if the market only ever appeared as a threshold being
  ;; crossed, the engine's contest spine would find no exchange to score
  ;; and the opposition role would go unpunched.
  ;; ======================================================================

  ;; L1: reprice a boom. Spreads widen and the credit boom turns into
  ;; strain — the same beat, because that IS what repricing a leveraged
  ;; expansion does.
  (:action reprice
    :parameters (?l - institution ?c - country)
    :precondition (and (funding-open ?l ?c) (boom ?c))
    :effect (and (wary ?l ?c) (not (funding-open ?l ?c))
                 (strained ?c) (not (boom ?c))
                 (decrease (buffer ?c) (repricing-cost))))

  ;; L1: reprice an economy that was not booming. Costlier funding, no
  ;; turn in the cycle — the split exists because the fragment has no
  ;; conditional effects.
  (:action reprice-calm
    :parameters (?l - institution ?c - country)
    :precondition (and (funding-open ?l ?c) (calm ?c))
    :effect (and (wary ?l ?c) (not (funding-open ?l ?c))
                 (decrease (buffer ?c) (repricing-cost))))

  ;; L1: contagion. The market reprices ?c because ?p is in crisis and
  ;; ?c's banks are on the hook for it. Three arguments, and the first
  ;; two are still (actor, target) — no dyad exemption needed.
  (:action reprice-peer
    :parameters (?l - institution ?c - country ?p - country)
    :precondition (and (funding-open ?l ?c) (not (= ?c ?p))
                       (in-crisis ?p) (exposed ?c ?p))
    :effect (and (wary ?l ?c) (not (funding-open ?l ?c))
                 (decrease (buffer ?c) (repricing-cost))))

  ;; L2: the sudden stop. Market access closes.
  (:action sudden-stop
    :parameters (?l - institution ?c - country)
    :precondition (and (wary ?l ?c))
    :effect (and (shut-out ?l ?c) (not (wary ?l ?c))
                 (decrease (buffer ?c) (repricing-cost))))

  ;; L2: a speculative attack on the peg. Burns reserves whether or not
  ;; it is met — the defence is a separate beat.
  (:action attack-peg
    :parameters (?l - institution ?c - country ?a - country)
    :precondition (and (pegged ?c ?a) (open-account ?c) (not (= ?c ?a)))
    :effect (and (decrease (buffer ?c) (defence-cost))))

  ;; L3: a run on the banks. The strained system becomes a crisis.
  (:action run-on-banks
    :parameters (?l - institution ?c - country)
    :precondition (and (strained ?c) (not (guaranteed ?c)))
    :effect (and (in-crisis ?c) (not (strained ?c))
                 (decrease (buffer ?c) (support-cost))))

  ;; L4: the market writes the country off. The top rung, and it needs
  ;; the sovereign already shut out and out of road.
  (:action cut-off
    :parameters (?l - institution ?c - country)
    :precondition (and (shut-out ?l ?c) (<= (buffer ?c) (default-ceiling)))
    :effect (and (in-default ?l ?c) (not (shut-out ?l ?c))))

  ;; ======================================================================
  ;; THE MARKET'S CONCILIATORY REGISTER — sign-neg, and therefore gated.
  ;;
  ;; Confidence returning for no reason is the topic's central
  ;; implausibility. The engine's thaw_from_nowhere charges these unless
  ;; the topic's driver menu (macrofin.lp) found a reason; what counts as
  ;; a reason to lend again is irreducibly topical, so the whole menu
  ;; lives there.
  ;; ======================================================================

  (:action resume-lending
    :parameters (?l - institution ?c - country)
    :precondition (and (wary ?l ?c))
    :effect (and (funding-open ?l ?c) (not (wary ?l ?c))))

  (:action restore-access
    :parameters (?l - institution ?c - country)
    :precondition (and (shut-out ?l ?c))
    :effect (and (wary ?l ?c) (not (shut-out ?l ?c))))

  ;; ======================================================================
  ;; THE SOVEREIGN AGAINST ITS CREDITORS — the other half of the spine.
  ;; ======================================================================

  ;; L2: capital controls. Directed at the lender, because that is who
  ;; they are aimed at; they also close the trilemma's open-account leg.
  (:action impose-controls
    :parameters (?c - country ?l - institution)
    :precondition (and (open-account ?c))
    :effect (and (controls ?c) (not (open-account ?c))))

  ;; L3: restructuring. From default it restores partial access; the
  ;; overhang clears and fiscal space comes back one rung.
  (:action restructure-debt
    :parameters (?c - country ?l - institution)
    :precondition (and (in-default ?l ?c) (space-exhausted ?c))
    :effect (and (restructured ?c) (shut-out ?l ?c) (not (in-default ?l ?c))
                 (space-tight ?c) (not (space-exhausted ?c))))

  ;; L3: restructuring pre-emptively, from a sudden stop rather than a
  ;; default — the same class, a different road onto it.
  (:action restructure-preemptive
    :parameters (?c - country ?l - institution)
    :precondition (and (shut-out ?l ?c) (not (restructured ?c)))
    :effect (and (restructured ?c) (space-tight ?c) (not (space-exhausted ?c))))

  ;; L4: the sovereign's own credit event. The top rung from its side.
  (:action default-on-debt
    :parameters (?c - country ?l - institution)
    :precondition (and (shut-out ?l ?c) (<= (buffer ?c) (default-ceiling)))
    :effect (and (in-default ?l ?c) (not (shut-out ?l ?c))
                 (space-exhausted ?c) (not (space-tight ?c))))

  ;; conciliatory: pay the maturity through the squeeze. Expensive, and
  ;; the strongest signal the sovereign can send.
  (:action honour-debt
    :parameters (?c - country ?l - institution)
    :precondition (and (>= (buffer ?c) (honour-floor))
                       (or (wary ?l ?c) (shut-out ?l ?c)))
    :effect (and (decrease (buffer ?c) (honour-floor))))

  ;; conciliatory: lift the controls again.
  (:action lift-controls
    :parameters (?c - country ?l - institution)
    :precondition (and (controls ?c))
    :effect (and (open-account ?c) (not (controls ?c))))

  ;; ======================================================================
  ;; [iMaPP] MACROPRUDENTIAL POLICY — the authority acting on its own
  ;; system. Neutral background on the coercive ladder: these are not
  ;; moves against anybody, which is exactly why the engine's dyadic
  ;; families leave them alone and the topic's own families price them.
  ;; ======================================================================

  ;; borrower-based tightening (LTV, DSTI, loan-to-income): the
  ;; instrument that actually cools a credit boom.
  (:action tighten-borrower
    :parameters (?c - country)
    :precondition (and (boom ?c) (not (tight-borrower ?c)))
    :effect (and (tight-borrower ?c) (calm ?c) (not (boom ?c))))

  ;; capital-based tightening (countercyclical buffer, conservation
  ;; buffer, risk weights): builds the resource rather than cooling the
  ;; cycle.
  (:action tighten-capital
    :parameters (?c - country)
    :precondition (and (not (tight-capital ?c)))
    :effect (and (tight-capital ?c) (increase (buffer ?c) 1)))

  ;; liquidity-based tightening (LCR, reserve requirements, loan-to-deposit)
  (:action tighten-liquidity
    :parameters (?c - country)
    :precondition (and (not (tight-liquidity ?c)))
    :effect (and (tight-liquidity ?c) (increase (buffer ?c) 1)))

  ;; FX-based tightening (open-FX-position limits, FX lending limits)
  (:action tighten-fx
    :parameters (?c - country)
    :precondition (and (not (tight-fx ?c)) (fx-debt ?c))
    :effect (and (tight-fx ?c)))

  ;; the countercyclical release: the buffer is there to be spent, and
  ;; releasing it in a downturn is what it was built for. Releasing it
  ;; into a boom is the topic's `release_into_boom` charge.
  (:action release-capital
    :parameters (?c - country)
    :precondition (and (tight-capital ?c))
    :effect (and (not (tight-capital ?c))))

  ;; loosening the borrower limits restarts the cycle.
  (:action loosen-borrower
    :parameters (?c - country)
    :precondition (and (calm ?c) (tight-borrower ?c))
    :effect (and (not (tight-borrower ?c)) (boom ?c) (not (calm ?c))))

  ;; ======================================================================
  ;; [CB] MONETARY AND FX POLICY
  ;; ======================================================================

  (:action hike-rate
    :parameters (?c - country)
    :precondition (and (not (tightened-money ?c)))
    :effect (and (tightened-money ?c) (not (eased-money ?c))
                 (increase (buffer ?c) 1)))

  (:action cut-rate
    :parameters (?c - country)
    :precondition (and (not (eased-money ?c)))
    :effect (and (eased-money ?c) (not (tightened-money ?c))))

  ;; defending the peg in the market. The pure reserve burn.
  (:action intervene-fx
    :parameters (?c - country ?a - country)
    :precondition (and (pegged ?c ?a) (not (= ?c ?a))
                       (>= (buffer ?c) (defence-floor)))
    :effect (and (decrease (buffer ?c) (defence-cost))))

  ;; abandoning the peg. Relief, unless the debt is in someone else's
  ;; currency — which is the topic's `original_sin` charge, not a
  ;; precondition.
  (:action devalue
    :parameters (?c - country ?a - country)
    :precondition (and (pegged ?c ?a) (not (= ?c ?a)))
    :effect (and (devalued ?c) (not (pegged ?c ?a)) (increase (buffer ?c) 1)))

  ;; [LV] lender of last resort. Bagehot says lend freely against good
  ;; collateral — doing it to an insolvent system is the doctrine charge.
  (:action provide-liquidity
    :parameters (?c - country)
    :precondition (and (>= (buffer ?c) (support-floor))
                       (or (strained ?c) (in-crisis ?c)))
    :effect (and (decrease (buffer ?c) (support-cost))))

  ;; ======================================================================
  ;; [LV] THE CRISIS-RESPONSE TAXONOMY
  ;; ======================================================================

  ;; a blanket deposit guarantee, paid for out of fiscal space. Two
  ;; variants, because the fragment has no conditional effects and the
  ;; rung it steps down from differs.
  (:action guarantee-deposits
    :parameters (?c - country)
    :precondition (and (in-crisis ?c) (not (guaranteed ?c)) (space-ample ?c))
    :effect (and (guaranteed ?c) (space-tight ?c) (not (space-ample ?c))))

  (:action guarantee-deposits-tight
    :parameters (?c - country)
    :precondition (and (in-crisis ?c) (not (guaranteed ?c)) (space-tight ?c))
    :effect (and (guaranteed ?c) (space-exhausted ?c) (not (space-tight ?c))))

  ;; a deposit freeze / bank holiday. Costs no fiscal space and buys
  ;; time; guaranteeing and then freezing is the sequence that destroys
  ;; the guarantee's credibility, and the topic charges it.
  (:action freeze-deposits
    :parameters (?c - country)
    :precondition (and (in-crisis ?c) (not (frozen ?c)))
    :effect (and (frozen ?c)))

  (:action unfreeze-deposits
    :parameters (?c - country)
    :precondition (and (frozen ?c))
    :effect (and (not (frozen ?c))))

  ;; public recapitalization, out of reserves and fiscal space both.
  (:action recapitalize
    :parameters (?c - country)
    :precondition (and (in-crisis ?c) (not (recapitalized ?c))
                       (>= (buffer ?c) (recap-floor)) (space-ample ?c))
    :effect (and (recapitalized ?c) (decrease (buffer ?c) (recap-cost))
                 (space-tight ?c) (not (space-ample ?c))))

  (:action recapitalize-tight
    :parameters (?c - country)
    :precondition (and (in-crisis ?c) (not (recapitalized ?c))
                       (>= (buffer ?c) (recap-floor)) (space-tight ?c))
    :effect (and (recapitalized ?c) (decrease (buffer ?c) (recap-cost))
                 (space-exhausted ?c) (not (space-tight ?c))))

  ;; nationalization: recapitalization by other means, and it does not
  ;; need the reserves — the state takes the equity instead of buying it.
  (:action nationalize
    :parameters (?c - country)
    :precondition (and (in-crisis ?c) (not (nationalized ?c)) (space-tight ?c))
    :effect (and (nationalized ?c) (recapitalized ?c)
                 (space-exhausted ?c) (not (space-tight ?c))))

  ;; the crisis closes. The banking system was recapitalized one way or
  ;; another and the run has stopped.
  (:action resolve-crisis
    :parameters (?c - country)
    :precondition (and (in-crisis ?c) (recapitalized ?c) (not (frozen ?c)))
    :effect (and (resolved ?c) (not (in-crisis ?c))))

  ;; ======================================================================
  ;; THIRD PARTIES — the exits, and who is eligible to open them.
  ;;
  ;; This is the topic's version of the cameo domain's mediation
  ;; precondition: the swap line is the cheapest way out of a funding
  ;; squeeze and almost nobody can extend one. It takes the reserve
  ;; currency AND a standing relationship — a central bank does not swap
  ;; with a stranger. On most boards that leaves exactly one candidate,
  ;; and the story either goes through it or does without.
  ;; ======================================================================

  (:action open-swap-line
    :parameters (?a - country ?c - country)
    :precondition (and (anchor ?a) (not (= ?a ?c)) (not (swap-line ?a ?c))
                       (or (partners ?a ?c) (exposed ?a ?c)))
    :effect (and (swap-line ?a ?c) (swap-line ?c ?a)
                 (increase (buffer ?c) (swap-relief))))

  (:action close-swap-line
    :parameters (?a - country ?c - country)
    :precondition (and (swap-line ?a ?c) (not (= ?a ?c)))
    :effect (and (not (swap-line ?a ?c)) (not (swap-line ?c ?a))))

  ;; a peer's bilateral line. Needs a partnership and a peer with the
  ;; means — the minnow bankrolling the whale is the topic's
  ;; `upstream_rescue` charge, not a precondition.
  (:action extend-bilateral
    :parameters (?a - country ?c - country)
    :precondition (and (partners ?a ?c) (not (= ?a ?c))
                       (>= (buffer ?a) (rescue-floor)))
    :effect (and (increase (buffer ?c) (bilateral-relief))
                 (decrease (buffer ?a) (bilateral-relief))))

  ;; ======================================================================
  ;; THE PROGRAM — request, grant, comply. Conditionality goes on the
  ;; record as a standing demand, and complying with it is what makes the
  ;; program a reason for the market to come back.
  ;; ======================================================================

  (:action request-program
    :parameters (?c - country ?i - institution)
    :precondition (and (not (program ?i ?c)) (program-provider ?i))
    :effect (and (adjustment-demanded ?i ?c)))

  (:action grant-program
    :parameters (?i - institution ?c - country)
    :precondition (and (adjustment-demanded ?i ?c) (not (program ?i ?c))
                       (program-provider ?i))
    :effect (and (program ?i ?c) (increase (buffer ?c) (program-relief))))

  (:action comply-conditionality
    :parameters (?c - country ?i - institution)
    :precondition (and (program ?i ?c) (adjustment-demanded ?i ?c))
    :effect (and (not (adjustment-demanded ?i ?c)) (tightened-money ?c)))

  (:action exit-program
    :parameters (?c - country ?i - institution)
    :precondition (and (program ?i ?c) (not (adjustment-demanded ?i ?c)))
    :effect (and (not (program ?i ?c))))
)
