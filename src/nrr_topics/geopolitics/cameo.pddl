;; What states do to each other, after the CAMEO event ontology (Conflict and Mediation Event
;; Observations), the coding scheme of news-derived event data such as GDELT and ICEWS. Each
;; action carries the CAMEO code it stands for, and each of the 20 top-level codes has one.
;; The sanctions are all under 17, coerce, as the topic reads them; the codebook has them
;; under 163, within reduce relations.
;;
;; The cast is a set of countries, each with one population group. The first parameter of an
;; action is who acts; the second, where the action is aimed at one, who it is aimed at.
;;
;; A pair of countries stands on one rung of a ladder,
;;     neutral <-> tense <-> hostile <-> in-conflict
;; and beside it holds ties: trade (partners), treaty, open talks, sanctions, aid, a front, an
;; occupation, an open demand or appeal. Each country has one number, its economy, which is
;; also its war chest: coercion and war spend it, rebuilding and tribute fill it.
;;
;;   symmetry    neutral, tense, hostile, in-conflict, partners, talks, allied and
;;               fresh-alliance hold both ways. Every action writes both directions and
;;               reads one, so an instance must state both.
;;   traits      major-power, strike-reach, adjacent, revisionist, dependent and
;;               population-of never change. Only a revisionist opens a dispute from
;;               neutral of its own accord; the others answer, or escalate what is open.
;;   siblings    there are no conditional effects: where the outcome depends on what stands,
;;               there are two actions (mediate, mediate-conflict; deescalate,
;;               deescalate-relief).
;;   relief      lifting sanctions or an occupation clears the discontent of the target's
;;               people, whatever had sown it: an approximation.
;;
;; What an instance states: one ladder rung per pair, both ways, and the symmetric ties both
;; ways; `dependent` one way only, for who needs whom more; one population group and an
;; economy per country. A war under way may have its aggressor on record (`initiated`) and an
;; occupation may stand. The constants have their values in cameo.py.
(define (domain cameo-toy)
  (:requirements :strips :typing :negative-preconditions
                 :disjunctive-preconditions :equality :numeric-fluents)
  (:types country group)

  (:predicates
    ;; the ladder: one rung per pair
    (neutral     ?s - country ?t - country)
    (tense       ?s - country ?t - country)
    (hostile     ?s - country ?t - country)
    (in-conflict ?s - country ?t - country)
    ;; the ties of a pair
    (partners    ?s - country ?t - country)      ; trade; tense partners are possible
    (talks       ?s - country ?t - country)      ; an open channel
    (allied      ?a - country ?b - country)
    (fresh-alliance ?s - country ?t - country)   ; made in this telling: not to be left in it
    ;; directed: the first does it to the second
    (sanctions   ?s - country ?t - country)
    (aid         ?s - country ?t - country)
    (mobilized   ?a - country ?t - country)      ; ?a's forces are massed against ?t
    (occupies    ?a - country ?b - country)
    (demanded    ?s - country ?t - country)      ; an open demand
    (appealed    ?s - country ?t - country)      ; an open appeal for support
    (initiated   ?s - country ?t - country)      ; ?s started the war that is on
    ;; traits
    (major-power ?c - country)                   ; read by no action
    (strike-reach ?c - country)                  ; can strike beyond its borders
    (adjacent    ?a - country ?b - country)
    (revisionist ?c - country)                   ; opens disputes from neutral
    (dependent   ?a - country ?b - country)      ; ?a's economy leans on ?b
    (population-of ?p - group ?g - country)
    ;; at home
    (discontent  ?p - group ?g - country)
    (protesting  ?p - group ?g - country)
    (repressed   ?p - group ?g - country)
    (uprising    ?p - group ?g - country)
    (reformed    ?g - country))

  (:functions
    (economy ?c - country)
    ;; constants, set in cameo.py
    (sanctions-reach)     ; a sanctioner's economy may be less than this below its target's
    (mobilization-floor)  ; the economy a front needs
    (war-chest)           ; ... an invasion or a war entry
    (strike-chest)        ; ... a long-range strike
    (campaign-chest)      ; ... a sustained offensive
    (deterrence-margin)   ; the edge that overrides a mobilized defender
    (spare-point)         ; the economy that aid and concessions need
    (capacity-ceiling)    ; the highest economy that still recovers
    (exhaustion)          ; the empty chest: surrender, occupation and liberation read it
    (heavy-toll)          ; the cost of war, and of severing a dependence
    (light-toll)          ; the cost of ordinary coercion
    (tribute)             ; the point that changes hands: aid, concessions, occupation
    (recovery-rate))

  ;; --- disputes and threats -----------------------------------------------------------------
  ; 10 demand: a revisionist opens a dispute
  (:action demand
    :parameters (?s ?t - country)
    :precondition (and (revisionist ?s) (neutral ?s ?t) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (demanded ?s ?t)
                 (not (neutral ?s ?t)) (not (neutral ?t ?s))))
  ; 10 demand: an ultimatum on a dispute already open, by anyone, allies included
  (:action press-demands
    :parameters (?s ?t - country)
    :precondition (and (or (tense ?s ?t) (hostile ?s ?t))
                       (not (demanded ?s ?t))
                       (not (= ?s ?t)))
    :effect (demanded ?s ?t))
  ; 10 demand: a leader facing protests picks a quarrel abroad, not with an ally; the
  ; protests pause, the grievance stays
  (:action divert
    :parameters (?g ?t - country ?p - group)
    :precondition (and (population-of ?p ?g) (protesting ?p ?g)
                       (neutral ?g ?t) (not (allied ?g ?t)))
    :effect (and (tense ?g ?t) (tense ?t ?g)
                 (not (neutral ?g ?t)) (not (neutral ?t ?g))
                 (not (protesting ?p ?g))))
  ; 11 disapprove: repression sours relations
  (:action condemn
    :parameters (?s ?g - country ?p - group)
    :precondition (and (repressed ?p ?g) (neutral ?s ?g))
    :effect (and (tense ?s ?g) (tense ?g ?s)
                 (not (neutral ?s ?g)) (not (neutral ?g ?s))))
  ; 13 threaten: the step to open hostility; it closes the talks. An alliance must be
  ; renounced first
  (:action threaten
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (not (allied ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (hostile ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))))
  ; 16 reduce relations: close the channel, the rung unchanged
  (:action expel-diplomats
    :parameters (?s ?t - country)
    :precondition (and (talks ?s ?t) (not (= ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t)))
    :effect (and (not (talks ?s ?t)) (not (talks ?t ?s))))

  ;; --- sanctions ----------------------------------------------------------------------------
  ; 17 coerce: sanctions between countries where neither depends on the other. Both
  ; pay, the trade tie is cut and the target's street sours. It takes some weight: an economy
  ; less than `sanctions-reach` below the target's, or above it
  (:action impose-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t))
                       (or (not (partners ?s ?t))
                           (and (not (dependent ?s ?t))
                                (not (dependent ?t ?s))))
                       (> (+ (economy ?s) (sanctions-reach)) (economy ?t)))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?t) (light-toll))
                 (decrease (economy ?s) (light-toll))))
  ; 17 coerce: the sanctioned answers in kind, whatever its weight; nothing material moves
  (:action counter-sanctions
    :parameters (?s ?t - country)
    :precondition (and (hostile ?s ?t) (sanctions ?t ?s)
                       (not (sanctions ?s ?t)) (not (= ?s ?t)))
    :effect (and (sanctions ?s ?t)))
  ; 17 coerce: cut off a partner that depends on you; it pays double
  (:action sanction-dependent
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t))
                       (partners ?s ?t) (dependent ?t ?s))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?t) (heavy-toll))
                 (decrease (economy ?s) (light-toll))))
  ; 17 coerce: cut off the partner you depend on; you pay double
  (:action sanction-supplier
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t))
                       (partners ?s ?t) (dependent ?s ?t))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?s) (heavy-toll))
                 (decrease (economy ?t) (light-toll))))
  ; 17 coerce: measures against an elite, on a pair that is only tense; trade goes on
  (:action targeted-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (tense ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t)) (not (= ?s ?t)))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)))
  ; 085 ease sanctions, once the pair has cooled below hostility
  (:action lift-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (sanctions ?s ?t) (population-of ?p ?t)
                       (not (hostile ?s ?t)) (not (in-conflict ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))
  ; 085 ease sanctions on a country that has reformed, hostility or not
  (:action reward-reform
    :parameters (?s ?t - country ?p - group)
    :precondition (and (sanctions ?s ?t) (reformed ?t)
                       (population-of ?p ?t)
                       (or (hostile ?s ?t) (in-conflict ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))

  ;; --- force --------------------------------------------------------------------------------
  ; 154 mobilize: open a front against one adversary; each front costs a point
  (:action mobilize
    :parameters (?a ?t - country)
    :precondition (and (hostile ?a ?t) (not (mobilized ?a ?t))
                       (>= (economy ?a) (mobilization-floor)) (not (= ?a ?t)))
    :effect (and (mobilized ?a ?t)
                 (decrease (economy ?a) (light-toll))))
  ; 0873 demobilize: stand one front down
  (:action demobilize
    :parameters (?a ?t - country)
    :precondition (and (mobilized ?a ?t) (not (= ?a ?t)))
    :effect (not (mobilized ?a ?t)))
  ; 15 exhibit force posture: side with an ally at war, straight to hostility with its
  ; enemy; the military entry is join-war
  (:action back-ally
    :parameters (?x ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (allied ?x ?t)
                       (not (allied ?x ?s))
                       (or (neutral ?x ?s) (tense ?x ?s)))
    :effect (and (hostile ?x ?s) (hostile ?s ?x)
                 (not (neutral ?x ?s)) (not (neutral ?s ?x))
                 (not (tense ?x ?s)) (not (tense ?s ?x))))
  ; 19 fight: enter an ally's war. The alliance is the road in, so no border or reach is
  ; needed, but the deterrence of `attack` holds
  (:action join-war
    :parameters (?x ?s ?t - country ?p - group)
    :precondition (and (in-conflict ?s ?t) (allied ?x ?t)
                       (hostile ?x ?s) (mobilized ?x ?s)
                       (population-of ?p ?s) (not (= ?x ?s))
                       (>= (economy ?x) (war-chest))
                       (or (not (mobilized ?s ?x))
                           (> (economy ?x) (+ (economy ?s) (deterrence-margin)))))
    :effect (and (in-conflict ?x ?s) (in-conflict ?s ?x)
                 (initiated ?x ?s)
                 (not (hostile ?x ?s)) (not (hostile ?s ?x))
                 (not (talks ?x ?s)) (not (talks ?s ?x))
                 (not (partners ?x ?s)) (not (partners ?s ?x))
                 (not (allied ?x ?s)) (not (allied ?s ?x))
                 (discontent ?p ?s)
                 (decrease (economy ?x) (heavy-toll))
                 (decrease (economy ?s) (heavy-toll))))
  ; 19 fight: a ground invasion over a shared border. A mobilized defender deters it unless
  ; the attacker's economy is more than `deterrence-margin` above. War ends talks, trade and
  ; alliance between the two, and costs both
  (:action attack
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (mobilized ?s ?t) (adjacent ?s ?t)
                       (population-of ?p ?t)
                       (>= (economy ?s) (war-chest))
                       (or (not (mobilized ?t ?s))
                           (> (economy ?s) (+ (economy ?t) (deterrence-margin)))))
    :effect (and (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (initiated ?s ?t)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (not (allied ?s ?t)) (not (allied ?t ?s))
                 (discontent ?p ?t)
                 (decrease (economy ?s) (heavy-toll))
                 (decrease (economy ?t) (heavy-toll))))
  ; 19 fight: a long-range strike opens the war, for those with the reach and a deeper chest
  (:action strike
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (mobilized ?s ?t) (strike-reach ?s)
                       (population-of ?p ?t) (not (= ?s ?t))
                       (>= (economy ?s) (strike-chest))
                       (or (not (mobilized ?t ?s))
                           (> (economy ?s) (+ (economy ?t) (deterrence-margin)))))
    :effect (and (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (initiated ?s ?t)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (not (allied ?s ?t)) (not (allied ?t ?s))
                 (discontent ?p ?t)
                 (decrease (economy ?s) (heavy-toll))
                 (decrease (economy ?t) (heavy-toll))))
  ; 19 fight: a sustained offensive in a war that is on; the target pays more
  (:action offensive
    :parameters (?s ?t - country ?p - group)
    :precondition (and (in-conflict ?s ?t) (mobilized ?s ?t)
                       (population-of ?p ?t)
                       (>= (economy ?s) (campaign-chest)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?s) (light-toll))
                 (decrease (economy ?t) (heavy-toll))))
  ; 19 fight: a border clash between hostile neighbours, short of war
  (:action skirmish
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (adjacent ?s ?t)
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) (light-toll))))
  ; 18 assault: sabotage, a cyber attack, a deniable strike; short of war, no border needed
  (:action covert-op
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t)
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) (light-toll))))
  ; 20 mass violence against the people of a country at war or under occupation. It costs
  ; the perpetrator nothing: collapsing forces can do it too
  (:action atrocity
    :parameters (?s ?t - country ?p - group)
    :precondition (and (or (in-conflict ?s ?t) (occupies ?s ?t))
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) (heavy-toll))))
  ; 192 occupy territory: an army at the border of a country whose chest is empty
  (:action occupy
    :parameters (?s ?t - country ?p - group)
    :precondition (and (in-conflict ?s ?t) (mobilized ?s ?t)
                       (adjacent ?s ?t) (population-of ?p ?t)
                       (not (occupies ?s ?t))
                       (<= (economy ?t) (exhaustion)))
    :effect (and (occupies ?s ?t)
                 (discontent ?p ?t)))
  ; 17 coerce: squeeze the occupied economy; its people sour
  (:action exploit-occupation
    :parameters (?s ?t - country ?p - group)
    :precondition (and (occupies ?s ?t) (population-of ?p ?t)
                       (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) (tribute))
                 (increase (economy ?s) (tribute))))
  ; 19 fight: the occupied drives out an occupier whose chest is empty
  (:action liberate
    :parameters (?s ?t - country)
    :precondition (and (occupies ?t ?s) (in-conflict ?s ?t)
                       (mobilized ?s ?t) (<= (economy ?t) (exhaustion))
                       (not (= ?s ?t)))
    :effect (not (occupies ?t ?s)))
  ; 0874 withdraw once the shooting has stopped, from a country whose street is calm
  (:action withdraw
    :parameters (?s ?t - country ?p - group)
    :precondition (and (occupies ?s ?t) (population-of ?p ?t)
                       (not (discontent ?p ?t))
                       (not (in-conflict ?s ?t)) (not (= ?s ?t)))
    :effect (not (occupies ?s ?t)))
  ; 0874 withdraw from a country whose street is not: its grievance goes with the army
  (:action withdraw-relief
    :parameters (?s ?t - country ?p - group)
    :precondition (and (occupies ?s ?t) (population-of ?p ?t)
                       (discontent ?p ?t)
                       (not (in-conflict ?s ?t)) (not (= ?s ?t)))
    :effect (and (not (occupies ?s ?t))
                 (not (discontent ?p ?t))))

  ;; --- talks and settlements ----------------------------------------------------------------
  ; 03 intend to cooperate: a meeting between countries on neutral terms opens a channel
  (:action summit
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (talks ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))
  ; 04 consult: talks on a tense pair
  (:action consult
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (not (= ?s ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))
  ; 045 mediate: a third party reopens talks under hostility. It is at odds with neither
  ; side, neutral to or trading with each, and trades with at least one
  (:action mediate
    :parameters (?m ?s ?t - country)
    :precondition (and (hostile ?s ?t) (not (= ?s ?t))
                       (or (neutral ?m ?s) (partners ?m ?s))
                       (not (hostile ?m ?s)) (not (in-conflict ?m ?s))
                       (or (neutral ?m ?t) (partners ?m ?t))
                       (not (hostile ?m ?t)) (not (in-conflict ?m ?t))
                       (or (partners ?m ?s) (partners ?m ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))
  ; 045 mediate: the same in open war, on the same terms
  (:action mediate-conflict
    :parameters (?m ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (not (= ?s ?t))
                       (or (neutral ?m ?s) (partners ?m ?s))
                       (not (hostile ?m ?s)) (not (in-conflict ?m ?s))
                       (or (neutral ?m ?t) (partners ?m ?t))
                       (not (hostile ?m ?t)) (not (in-conflict ?m ?t))
                       (or (partners ?m ?s) (partners ?m ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))
  ; 126 reject mediation: a belligerent walks out of the wartime talks
  (:action reject-mediation
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (talks ?s ?t)
                       (not (= ?s ?t)))
    :effect (and (not (talks ?s ?t)) (not (talks ?t ?s))))
  ; 0871 ceasefire: war to hostility, through talks
  (:action ceasefire
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (hostile ?t ?s)
                 (not (in-conflict ?s ?t)) (not (in-conflict ?t ?s))
                 (not (initiated ?s ?t)) (not (initiated ?t ?s))))
  ; 08 yield: hostile to tense, through talks, by a country with no sanctions on the other
  (:action deescalate
    :parameters (?s ?t - country)
    :precondition (and (hostile ?s ?t) (talks ?s ?t)
                       (not (sanctions ?s ?t)) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))))
  ; 08 yield: the same by one that has, and lifts them
  (:action deescalate-relief
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (talks ?s ?t)
                       (sanctions ?s ?t) (population-of ?p ?t)
                       (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))
  ; 05 diplomatic cooperation: tense to neutral, through talks; open demands are dropped
  (:action negotiate
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (neutral ?s ?t) (neutral ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (demanded ?s ?t)) (not (demanded ?t ?s))))
  ; 08 yield: meet an open demand on a tense pair. No talks are needed: a point of
  ; economy buys the peace
  (:action concede-demand
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (demanded ?t ?s)
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (neutral ?s ?t) (neutral ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (demanded ?t ?s))
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))
  ; 08 yield: the same under hostility, one rung down
  (:action concede-under-duress
    :parameters (?s ?t - country)
    :precondition (and (hostile ?s ?t) (demanded ?t ?s)
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (demanded ?t ?s))
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))
  ; 08 yield: the street ends the war. The protests go on
  (:action yield-to-pressure
    :parameters (?g ?t - country ?p - group)
    :precondition (and (in-conflict ?g ?t)
                       (population-of ?p ?g) (protesting ?p ?g)
                       (not (= ?g ?t)))
    :effect (and (hostile ?g ?t) (hostile ?t ?g)
                 (not (in-conflict ?g ?t)) (not (in-conflict ?t ?g))
                 (not (initiated ?g ?t)) (not (initiated ?t ?g))))
  ; 0874 surrender: an empty chest ends the war; the loser's front stands down
  (:action surrender
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (<= (economy ?s) (exhaustion))
                       (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (hostile ?t ?s)
                 (not (in-conflict ?s ?t)) (not (in-conflict ?t ?s))
                 (not (mobilized ?s ?t))
                 (not (initiated ?s ?t)) (not (initiated ?t ?s))))

  ;; --- aid, trade and alliances -------------------------------------------------------------
  ; 07 provide aid: the first gift, between neutrals, makes them partners
  (:action provide-aid
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (partners ?s ?t))
                       (not (sanctions ?s ?t)) (not (sanctions ?t ?s))
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (aid ?s ?t)
                 (partners ?s ?t) (partners ?t ?s)
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))
  ; 07 provide aid: fund a poorer partner's front against ?adv, never one aimed at an ally
  (:action sustain-ally
    :parameters (?s ?t ?adv - country)
    :precondition (and (partners ?s ?t) (mobilized ?t ?adv)
                       (not (allied ?s ?adv))
                       (> (economy ?s) (economy ?t))
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t))
                       (not (= ?s ?adv)) (not (= ?t ?adv)))
    :effect (and (aid ?s ?t)
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))
  ; 07 provide military aid: put a poorer, threatened ally on a war footing
  (:action arm-ally
    :parameters (?s ?t ?adv - country)
    :precondition (and (allied ?s ?t) (not (mobilized ?t ?adv))
                       (not (allied ?s ?adv))
                       (or (hostile ?t ?adv) (in-conflict ?t ?adv))
                       (> (economy ?s) (economy ?t))
                       (>= (economy ?s) (spare-point))
                       (not (= ?s ?t)) (not (= ?t ?adv)) (not (= ?s ?adv)))
    :effect (and (mobilized ?t ?adv)
                 (decrease (economy ?s) (tribute))))
  ; 07 provide military aid: the same for a trade partner with no treaty
  (:action arm-partner
    :parameters (?s ?t ?adv - country)
    :precondition (and (partners ?s ?t) (not (allied ?s ?t))
                       (not (mobilized ?t ?adv))
                       (not (allied ?s ?adv))
                       (not (hostile ?s ?t)) (not (in-conflict ?s ?t))
                       (or (hostile ?t ?adv) (in-conflict ?t ?adv))
                       (> (economy ?s) (economy ?t))
                       (>= (economy ?s) (spare-point))
                       (not (= ?s ?t)) (not (= ?t ?adv)) (not (= ?s ?adv)))
    :effect (and (mobilized ?t ?adv)
                 (decrease (economy ?s) (tribute))))
  ; 02 appeal: a country facing an enemy ?adv asks a third for support
  (:action appeal-for-support
    :parameters (?s ?t ?adv - country)
    :precondition (and (or (hostile ?s ?adv) (in-conflict ?s ?adv))
                       (not (appealed ?s ?t))
                       (not (hostile ?s ?t)) (not (in-conflict ?s ?t))
                       (not (= ?s ?t)) (not (= ?t ?adv)) (not (= ?s ?adv)))
    :effect (appealed ?s ?t))
  ; 07 provide aid: the appeal is met, on a tense pair too
  (:action answer-appeal
    :parameters (?s ?t - country)
    :precondition (and (appealed ?t ?s)
                       (not (hostile ?s ?t)) (not (in-conflict ?s ?t))
                       (not (sanctions ?s ?t)) (not (sanctions ?t ?s))
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (aid ?s ?t)
                 (partners ?s ?t) (partners ?t ?s)
                 (not (appealed ?t ?s))
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))
  ; 162 reduce or stop aid, once relations sour
  (:action cut-aid
    :parameters (?s ?t - country)
    :precondition (and (aid ?s ?t) (not (= ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t)
                           (in-conflict ?s ?t)))
    :effect (not (aid ?s ?t)))
  ; 06 material cooperation: neutrals become trade partners; not across sanctions
  (:action forge-ties
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (partners ?s ?t))
                       (not (sanctions ?s ?t)) (not (sanctions ?t ?s))
                       (not (= ?s ?t)))
    :effect (and (partners ?s ?t) (partners ?t ?s)))
  ; 16 reduce relations: a partnership wound down once relations sour, by either side
  (:action cut-ties
    :parameters (?s ?t - country)
    :precondition (and (partners ?s ?t) (not (= ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t)
                           (in-conflict ?s ?t)))
    :effect (and (not (partners ?s ?t)) (not (partners ?t ?s))))
  ; 057 sign a formal agreement: two countries with a common enemy ?c ally against it
  (:action form-alliance
    :parameters (?a ?b ?c - country)
    :precondition (and (not (allied ?a ?b))
                       (or (neutral ?a ?b) (partners ?a ?b))
                       (not (tense ?a ?b))
                       (not (hostile ?a ?b)) (not (in-conflict ?a ?b))
                       (not (sanctions ?a ?b)) (not (sanctions ?b ?a))
                       (or (hostile ?a ?c) (in-conflict ?a ?c))
                       (or (hostile ?b ?c) (in-conflict ?b ?c))
                       (not (= ?a ?b)) (not (= ?a ?c)) (not (= ?b ?c)))
    :effect (and (allied ?a ?b) (allied ?b ?a)
                 (fresh-alliance ?a ?b) (fresh-alliance ?b ?a)))
  ; 16 reduce relations: leave an ally for a stronger trade partner
  (:action defect-to
    :parameters (?a ?b ?c - country)
    :precondition (and (allied ?a ?b) (not (allied ?a ?c))
                       (not (fresh-alliance ?a ?b))
                       (partners ?a ?c) (neutral ?a ?c)
                       (> (economy ?c) (economy ?b))
                       (not (= ?a ?b)) (not (= ?a ?c)) (not (= ?b ?c)))
    :effect (and (not (allied ?a ?b)) (not (allied ?b ?a))
                 (allied ?a ?c) (allied ?c ?a)
                 (fresh-alliance ?a ?c) (fresh-alliance ?c ?a)))
  ; 16 reduce relations: end an alliance that relations no longer bear
  (:action renounce-alliance
    :parameters (?a ?b - country)
    :precondition (and (allied ?a ?b) (not (= ?a ?b))
                       (not (fresh-alliance ?a ?b))
                       (or (tense ?a ?b) (hostile ?a ?b)
                           (in-conflict ?a ?b)))
    :effect (and (not (allied ?a ?b)) (not (allied ?b ?a))))
  ; 06 material cooperation: a week of rebuilding
  (:action recover
    :parameters (?c - country)
    :precondition (and (<= (economy ?c) (capacity-ceiling)))
    :effect (and (increase (economy ?c) (recovery-rate))))

  ;; --- judging a war ------------------------------------------------------------------------
  ; 11 disapprove: a neutral turns against a country at war. Not against the victim on
  ; record, nor an ally, nor for the sake of an enemy
  (:action condemn-aggression
    :parameters (?x ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (neutral ?x ?s)
                       (not (allied ?x ?s))
                       (not (initiated ?t ?s))
                       (not (hostile ?x ?t))
                       (not (in-conflict ?x ?t)))
    :effect (and (tense ?x ?s) (tense ?s ?x)
                 (not (neutral ?x ?s)) (not (neutral ?s ?x))))
  ; 09 investigate: a formal inquiry into the aggressor on record
  (:action open-investigation
    :parameters (?x ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (initiated ?s ?t)
                       (neutral ?x ?s)
                       (not (allied ?x ?s))
                       (not (hostile ?x ?t))
                       (not (in-conflict ?x ?t))
                       (not (= ?x ?s)) (not (= ?x ?t)) (not (= ?s ?t)))
    :effect (and (tense ?x ?s) (tense ?s ?x)
                 (not (neutral ?x ?s)) (not (neutral ?s ?x))))

  ;; --- at home ------------------------------------------------------------------------------
  ; 14 protest
  (:action protest
    :parameters (?p - group ?g - country)
    :precondition (and (population-of ?p ?g) (discontent ?p ?g))
    :effect (protesting ?p ?g))
  ; 175 repress the protest
  (:action crackdown
    :parameters (?g - country ?p - group)
    :precondition (protesting ?p ?g)
    :effect (and (repressed ?p ?g) (not (protesting ?p ?g))))
  ; 083 accede to demands for political reform: the protests and the grievance end
  (:action concede
    :parameters (?g - country ?p - group)
    :precondition (protesting ?p ?g)
    :effect (and (reformed ?g)
                 (not (protesting ?p ?g))
                 (not (discontent ?p ?g))))
  ; 01 public statement: words alone pause the protests; the grievance stays
  (:action promise-reforms
    :parameters (?g - country ?p - group)
    :precondition (protesting ?p ?g)
    :effect (not (protesting ?p ?g)))
  ; 14 protest: under standing repression, protest becomes an uprising
  (:action rise-up
    :parameters (?p - group ?g - country)
    :precondition (and (population-of ?p ?g) (protesting ?p ?g)
                       (repressed ?p ?g))
    :effect (and (uprising ?p ?g)
                 (not (protesting ?p ?g))))
  ; 175 repress the uprising; the grievance stays
  (:action crush-uprising
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (uprising ?p ?g))
    :effect (and (repressed ?p ?g)
                 (not (uprising ?p ?g))
                 (decrease (economy ?g) (light-toll))))
  ; 14 protest: the uprising wins, and a new leadership reforms
  (:action government-falls
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (uprising ?p ?g))
    :effect (and (reformed ?g)
                 (not (uprising ?p ?g))
                 (not (discontent ?p ?g))
                 (not (repressed ?p ?g))
                 (decrease (economy ?g) (light-toll))))
  ; 0811 ease restrictions: lift the repression, once the street is quiet
  (:action ease-repression
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (repressed ?p ?g)
                       (not (protesting ?p ?g)) (not (uprising ?p ?g)))
    :effect (not (repressed ?p ?g)))
  ; 1721 restrict political freedoms: the reforms are rolled back
  (:action backslide
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (reformed ?g))
    :effect (and (not (reformed ?g))
                 (discontent ?p ?g))))
