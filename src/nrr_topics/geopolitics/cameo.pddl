;; What states do to each other, after the CAMEO event ontology (Conflict and Mediation Event
;; Observations), the coding scheme of news-derived event data such as GDELT and ICEWS. Each
;; action carries the code it stands for, in the wording of the codebook (the CAMEO manual,
;; version 1.1b3; GDELT's lookup table words some codes otherwise, 105 as "demand mediation").
;; 19 of the 20 top-level codes have one: statements (01) change nothing here.
;;
;; The cast is a set of countries, each with one population group, and up to three
;; international bodies: the UN Security Council, a criminal court, a relief agency. The first
;; parameter of an action is who acts; the second, where the action is aimed at someone, who
;; it is aimed at.
;;
;; A pair of countries stands on one rung of a ladder,
;;     neutral <-> tense <-> hostile <-> in-conflict
;; and beside it holds ties: trade (partners), treaty, open talks, sanctions, aid, a front, an
;; occupation, a blockade, an open demand or appeal. Each country has one number, its economy,
;; which is also its war chest: coercion and war spend it, rebuilding and tribute fill it. An
;; empty chest is 0 or less: there is no floor, and what is below 0 is debt.
;;
;;   symmetry    neutral, tense, hostile, in-conflict, partners, talks, allied, truce, detente
;;               and fresh-alliance hold both ways. Every action writes both directions and
;;               reads one, so an instance must state both.
;;   traits      major-power, permanent-member, strike-reach, adjacent, revisionist,
;;               nuclear-programme, court-reach and population-of never change. Only a
;;               revisionist opens a dispute from neutral of its own accord; the others
;;               answer, or escalate what is open.
;;   settling    every step down leaves a detente, and the end of a war a truce. Under a
;;               detente neither side demands, threatens, sanctions or attacks, openly or
;;               not: it ends when an earlier attack is attributed, a truce is broken,
;;               peacekeepers are expelled, a blockade is run, an atrocity committed or
;;               enrichment stepped up.
;;               Reforms rolled back bring sanctions back too.
;;   blockade    closing the ports takes massed forces, keeping them closed does not. So it
;;               outlives a front stood down and a truce, until it is eased or run.
;;   siblings    where the outcome of a settlement depends on what stands, there are two
;;               actions (mediate, mediate-conflict; deescalate, deescalate-relief).
;;               Conditional effects only move a pair one rung, whichever it is on.
;;   relief      lifting sanctions or an occupation clears the discontent of the target's
;;               people, whatever had sown it: an approximation.
;;
;; What an instance states: one ladder rung per pair, both ways, and the symmetric ties both
;; ways; `dependent` one way only, for who needs whom more; one population group and an
;; economy per country. A war under way may have its aggressor on record (`initiated`) and an
;; occupation may stand. The constants have their values in cameo.py.
(define (domain cameo-toy)
  (:requirements :strips :typing :negative-preconditions
                 :disjunctive-preconditions :equality :numeric-fluents
                 :quantified-preconditions :conditional-effects)
  (:types country group body)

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
    (blockades   ?s - country ?t - country)
    (energy-cut  ?s - country ?t - country)
    (proxies     ?s - country ?t - country)      ; ?s arms a militia inside ?t
    (deniable    ?s - country ?t - country)      ; ?s has hit ?t, and nobody has said so
    (detained    ?s - country ?t - country)      ; ?s holds citizens of ?t
    (atrocities  ?s - country ?t - country)      ; on record
    (tabled      ?s - country ?t - country)      ; ?s has a draft on ?t before the Council
    (peacekeepers ?s - country ?t - country)     ; on ?s's side of the line with ?t
    ;; what a settlement leaves, both ways
    (truce       ?s - country ?t - country)      ; a war has stopped; only break-truce reopens it
    (detente     ?s - country ?t - country)      ; a step down was just taken: neither demands,
                                                 ; threatens, sanctions or attacks until
                                                 ; something ends it
    ;; traits
    (major-power ?c - country)                   ; must sanction before it uses force, or
                                                 ; be revisionist; can escort ships
    (strike-reach ?c - country)                  ; can strike beyond its borders
    (adjacent    ?a - country ?b - country)
    (revisionist ?c - country)                   ; opens disputes from neutral
    (dependent   ?a - country ?b - country)      ; ?a's economy leans on ?b
    (permanent-member ?c - country)              ; of the UN Security Council, with a veto
    (nuclear-programme ?c - country)             ; a disputed one
    (court-reach ?c - country)                   ; crimes on its soil are the court's to try
    (population-of ?p - group ?g - country)
    (council     ?u - body)                      ; the UN Security Council
    (court       ?u - body)                      ; an international criminal court
    (relief-agency ?u - body)
    ;; at home
    (discontent  ?p - group ?g - country)
    (protesting  ?p - group ?g - country)
    (repressed   ?p - group ?g - country)
    (uprising    ?p - group ?g - country)
    (reformed    ?g - country)
    (rolled-back ?g - country)                   ; it has gone back on its reforms
    (martial-law ?g - country)
    (recovering  ?g - country)                   ; it has had its week of rebuilding
    ;; what war does to people
    (war-torn    ?g - country)
    (in-need     ?p - group ?g - country)        ; without food, shelter or safety
    (relief-access ?g - country)                 ; aid convoys are let through
    (seeking-refuge ?p - group ?h - country)     ; at the border of ?h
    (turned-away ?p - group ?h - country)
    (insurgency  ?p - group ?s - country)        ; in arms against the occupier ?s
    ;; before the world
    (resolution  ?t - country)                   ; the Council demands that ?t stop
    (vetoed      ?t - country)                   ; it could not
    (warrants    ?s - country)                   ; the court wants its leaders
    (enriching   ?c - country)                   ; at a level well beyond the one the telling
                                                 ; opens with, whatever that one breaks
    (inspected   ?c - country))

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
    (stalemate)           ; below this economy a belligerent is hurting: a ceasefire needs one
    (aid-reach)           ; a donor's economy may be less than this below the receiver's
    (exhaustion)          ; the empty chest, or less: surrender, occupation and liberation read it
    (heavy-toll)          ; the cost of war, and of severing a dependence
    (light-toll)          ; the cost of ordinary coercion
    (tribute)             ; the point that changes hands: aid, concessions, occupation
    (recovery-rate))

  ;; --- disputes and threats -----------------------------------------------------------------
  ; 102 demand policy: a revisionist opens a dispute
  (:action demand
    :parameters (?s ?t - country)
    :precondition (and (not (detente ?s ?t))
                       (revisionist ?s) (neutral ?s ?t) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (demanded ?s ?t)
                 (not (neutral ?s ?t)) (not (neutral ?t ?s))))
  ; 105 demand that the target yields, on a dispute already open: by anyone, allies included
  (:action press-demands
    :parameters (?s ?t - country)
    :precondition (and (not (detente ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t))
                       (not (demanded ?s ?t))
                       (not (= ?s ?t)))
    :effect (demanded ?s ?t))
  ; 100 demand: a leader facing protests picks a quarrel abroad, not with an ally; the
  ; protests pause, the grievance stays
  (:action divert
    :parameters (?g ?t - country ?p - group)
    :precondition (and (not (detente ?g ?t))
                       (population-of ?p ?g) (protesting ?p ?g)
                       (neutral ?g ?t) (not (allied ?g ?t)))
    :effect (and (tense ?g ?t) (tense ?t ?g)
                 (not (neutral ?g ?t)) (not (neutral ?t ?g))
                 (not (protesting ?p ?g))))
  ; 111 denounce: repression sours relations
  (:action condemn
    :parameters (?s ?g - country ?p - group)
    :precondition (and (repressed ?p ?g) (neutral ?s ?g))
    :effect (and (tense ?s ?g) (tense ?g ?s)
                 (not (neutral ?s ?g)) (not (neutral ?g ?s))))
  ; 138 threaten with force: the step to open hostility; it closes the talks. An alliance must be
  ; renounced first
  (:action threaten
    :parameters (?s ?t - country)
    :precondition (and (not (detente ?s ?t))
                       (tense ?s ?t) (not (allied ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (hostile ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))))
  ; 161 break diplomatic relations: close the channel, the rung unchanged
  (:action expel-diplomats
    :parameters (?s ?t - country)
    :precondition (and (talks ?s ?t) (not (= ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t)))
    :effect (and (not (talks ?s ?t)) (not (talks ?t ?s))))

  ;; --- sanctions ----------------------------------------------------------------------------
  ; 163 sanctions between countries where neither depends on the other. Both pay, the trade
  ; tie is cut and the target's street sours. It takes some weight, an economy less than
  ; `sanctions-reach` below the target's, or the Security Council behind it
  (:action impose-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (or (not (detente ?s ?t)) (rolled-back ?t))
                       (hostile ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t))
                       (or (not (partners ?s ?t))
                           (and (not (dependent ?s ?t))
                                (not (dependent ?t ?s))))
                       (or (> (+ (economy ?s) (sanctions-reach)) (economy ?t))
                           (resolution ?t)))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?t) (light-toll))
                 (decrease (economy ?s) (light-toll))))
  ; 163 sanctions: the sanctioned answers in kind, whatever its weight; nothing material moves
  (:action counter-sanctions
    :parameters (?s ?t - country)
    :precondition (and (not (detente ?s ?t))
                       (hostile ?s ?t) (sanctions ?t ?s)
                       (not (sanctions ?s ?t)) (not (= ?s ?t)))
    :effect (and (sanctions ?s ?t)))
  ; 163 embargo: cut off a partner that depends on you; it pays double
  (:action sanction-dependent
    :parameters (?s ?t - country ?p - group)
    :precondition (and (or (not (detente ?s ?t)) (rolled-back ?t))
                       (hostile ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t))
                       (partners ?s ?t) (dependent ?t ?s))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?t) (heavy-toll))
                 (decrease (economy ?s) (light-toll))))
  ; 163 embargo: cut off the partner you depend on; you pay double
  (:action sanction-supplier
    :parameters (?s ?t - country ?p - group)
    :precondition (and (or (not (detente ?s ?t)) (rolled-back ?t))
                       (hostile ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t))
                       (partners ?s ?t) (dependent ?s ?t))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?s) (heavy-toll))
                 (decrease (economy ?t) (light-toll))))
  ; 163 sanctions: measures against an elite, on a pair that is only tense; trade goes on
  (:action targeted-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (or (not (detente ?s ?t)) (rolled-back ?t))
                       (tense ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t)) (not (= ?s ?t)))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)))
  ; 085 ease sanctions, once the pair has cooled below hostility: not on a country that arms
  ; a militia against ?s, has leaders wanted by the court or enriches past the limits
  (:action lift-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (not (enriching ?t))
                       (not (proxies ?t ?s)) (not (warrants ?t))
                       (sanctions ?s ?t) (population-of ?p ?t)
                       (not (hostile ?s ?t)) (not (in-conflict ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (detente ?s ?t) (detente ?t ?s)
                 (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))
  ; 085 ease sanctions on a country that has reformed, hostility or not. A war that is on
  ; goes on
  (:action reward-reform
    :parameters (?s ?t - country ?p - group)
    :precondition (and (sanctions ?s ?t) (reformed ?t)
                       (population-of ?p ?t)
                       (or (hostile ?s ?t) (in-conflict ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (when (hostile ?s ?t) (and (detente ?s ?t) (detente ?t ?s)))
                 (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))

  ;; --- force --------------------------------------------------------------------------------
  ; 154 mobilize: open a front against one adversary; each front costs a point
  (:action mobilize
    :parameters (?a ?t - country)
    :precondition (and (hostile ?a ?t) (not (mobilized ?a ?t))
                       (>= (economy ?a) (mobilization-floor)) (not (= ?a ?t)))
    :effect (and (mobilized ?a ?t)
                 (decrease (economy ?a) (light-toll))))
  ; 0873 demobilize: stand one front down, once relations allow it
  (:action demobilize
    :parameters (?a ?t - country)
    :precondition (and (or (detente ?a ?t) (neutral ?a ?t) (tense ?a ?t))
                       (mobilized ?a ?t) (not (= ?a ?t)))
    :effect (not (mobilized ?a ?t)))
  ; 150 exhibit military power: side with an ally at war, straight to hostility with its
  ; enemy; the military entry is join-war
  (:action back-ally
    :parameters (?x ?s ?t - country)
    :precondition (and (not (detente ?x ?s))
                       (in-conflict ?s ?t) (allied ?x ?t)
                       (not (allied ?x ?s))
                       (or (neutral ?x ?s) (tense ?x ?s)))
    :effect (and (hostile ?x ?s) (hostile ?s ?x)
                 (not (neutral ?x ?s)) (not (neutral ?s ?x))
                 (not (tense ?x ?s)) (not (tense ?s ?x))))
  ; 190 fight: enter an ally's war. The alliance is the road in, so no border or reach is
  ; needed, but the deterrence of `attack` holds
  (:action join-war
    :parameters (?x ?s ?t - country ?p - group)
    :precondition (and (not (truce ?x ?s))
                       (or (not (major-power ?x)) (revisionist ?x) (sanctions ?x ?s))
                       (not (detente ?x ?s))
                       (in-conflict ?s ?t) (allied ?x ?t)
                       (hostile ?x ?s) (mobilized ?x ?s)
                       (population-of ?p ?s) (not (= ?x ?s))
                       (>= (economy ?x) (war-chest))
                       (or (not (mobilized ?s ?x))
                           (> (economy ?x) (+ (economy ?s) (deterrence-margin)))))
    :effect (and (war-torn ?s)
                 (in-conflict ?x ?s) (in-conflict ?s ?x)
                 ; joining the defence is not starting a war
                 (when (not (initiated ?s ?t)) (initiated ?x ?s))
                 (not (hostile ?x ?s)) (not (hostile ?s ?x))
                 (not (talks ?x ?s)) (not (talks ?s ?x))
                 (not (partners ?x ?s)) (not (partners ?s ?x))
                 (not (allied ?x ?s)) (not (allied ?s ?x))
                 (discontent ?p ?s)
                 (decrease (economy ?x) (heavy-toll))
                 (decrease (economy ?s) (heavy-toll))))
  ; 194 artillery and tanks: a ground invasion over a shared border. A mobilized defender
  ; deters it unless the attacker's economy is more than `deterrence-margin` above, and nobody
  ; invades a country much stronger than itself. War ends talks, trade and alliance between
  ; the two, and costs both
  (:action attack
    :parameters (?s ?t - country ?p - group)
    :precondition (and (not (truce ?s ?t))
                       (or (not (major-power ?s)) (revisionist ?s) (sanctions ?s ?t))
                       (not (detente ?s ?t))
                       (hostile ?s ?t) (mobilized ?s ?t) (adjacent ?s ?t)
                       (population-of ?p ?t)
                       (>= (economy ?s) (war-chest))
                       (> (+ (economy ?s) (sanctions-reach)) (economy ?t))
                       (or (not (mobilized ?t ?s))
                           (> (economy ?s) (+ (economy ?t) (deterrence-margin)))))
    :effect (and (war-torn ?t)
                 (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (initiated ?s ?t)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (not (allied ?s ?t)) (not (allied ?t ?s))
                 (discontent ?p ?t)
                 (decrease (economy ?s) (heavy-toll))
                 (decrease (economy ?t) (heavy-toll))))
  ; 195 aerial weapons: a long-range strike opens the war, for those with the reach and a
  ; deeper chest, not on a much stronger country
  (:action strike
    :parameters (?s ?t - country ?p - group)
    :precondition (and (not (truce ?s ?t))
                       (or (not (major-power ?s)) (revisionist ?s) (sanctions ?s ?t))
                       (not (detente ?s ?t))
                       (hostile ?s ?t) (mobilized ?s ?t) (strike-reach ?s)
                       (population-of ?p ?t) (not (= ?s ?t))
                       (>= (economy ?s) (strike-chest))
                       (> (+ (economy ?s) (sanctions-reach)) (economy ?t))
                       (or (not (mobilized ?t ?s))
                           (> (economy ?s) (+ (economy ?t) (deterrence-margin)))))
    :effect (and (war-torn ?t)
                 (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (initiated ?s ?t)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (not (allied ?s ?t)) (not (allied ?t ?s))
                 (discontent ?p ?t)
                 (decrease (economy ?s) (heavy-toll))
                 (decrease (economy ?t) (heavy-toll))))
  ; 194 fight: a sustained offensive in a war that is on; the target pays more, and people
  ; are left without shelter
  (:action offensive
    :parameters (?s ?t - country ?p - group)
    :precondition (and (in-conflict ?s ?t) (mobilized ?s ?t)
                       (population-of ?p ?t)
                       (>= (economy ?s) (campaign-chest)))
    :effect (and (in-need ?p ?t) (war-torn ?t)
                 (discontent ?p ?t)
                 (decrease (economy ?s) (light-toll))
                 (decrease (economy ?t) (heavy-toll))))
  ; 193 small arms: a border clash between hostile neighbours, short of war, at a cost to both
  (:action skirmish
    :parameters (?s ?t - country ?p - group)
    :precondition (and (not (detente ?s ?t))
                       (hostile ?s ?t) (adjacent ?s ?t)
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) (light-toll))
                 (decrease (economy ?s) (light-toll))))
  ; 180 unconventional violence: sabotage or a deniable strike; short of war, no border
  ; needed. One at a time: the next waits until somebody has named the author of this one
  (:action covert-op
    :parameters (?s ?t - country ?p - group)
    :precondition (and (not (detente ?s ?t))
                       (not (deniable ?s ?t))
                       (hostile ?s ?t)
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (deniable ?s ?t)
                 (discontent ?p ?t)
                 (decrease (economy ?t) (light-toll))))
  ; 202 mass killings, by an occupier facing an insurgency or an invader with its army in the
  ; country. It breaks the insurgency; it costs a point, stays on the record, and opens the
  ; road to the Council and the court
  (:action atrocity
    :parameters (?s ?t - country ?p - group)
    :precondition (and (or (and (occupies ?s ?t) (insurgency ?p ?s))
                           (and (in-conflict ?s ?t) (initiated ?s ?t) (mobilized ?s ?t)
                                (adjacent ?s ?t)))
                       (not (atrocities ?s ?t))
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (atrocities ?s ?t) (discontent ?p ?t) (in-need ?p ?t) (war-torn ?t)
                 (not (insurgency ?p ?s))
                 (not (detente ?s ?t)) (not (detente ?t ?s))
                 (decrease (economy ?s) (light-toll))
                 (decrease (economy ?t) (heavy-toll))))
  ; 192 occupy territory: an army at the border of a country whose chest is empty, by one
  ; whose chest is not and whose own land is free
  (:action occupy
    :parameters (?s ?t - country ?p - group)
    :precondition (and (not (occupies ?t ?s))
                       (>= (economy ?s) (spare-point))
                       (in-conflict ?s ?t) (mobilized ?s ?t)
                       (adjacent ?s ?t) (population-of ?p ?t)
                       (not (occupies ?s ?t))
                       (<= (economy ?t) (exhaustion)))
    :effect (and (in-need ?p ?t)
                 (occupies ?s ?t)
                 (discontent ?p ?t)))
  ; 1711 confiscate property: squeeze the occupied economy, while it has anything left and
  ; its people are not in arms; they sour
  (:action exploit-occupation
    :parameters (?s ?t - country ?p - group)
    :precondition (and (> (economy ?t) (exhaustion)) (not (insurgency ?p ?s))
                       (occupies ?s ?t) (population-of ?p ?t)
                       (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) (tribute))
                 (increase (economy ?s) (tribute))))
  ; 190 fight: the occupied drives out an occupier whose chest is empty, or who has the
  ; people in arms behind the lines; its front breaks up
  (:action liberate
    :parameters (?s ?t - country ?p - group)
    :precondition (and (occupies ?t ?s) (in-conflict ?s ?t) (population-of ?p ?s)
                       (mobilized ?s ?t)
                       (or (<= (economy ?t) (exhaustion)) (insurgency ?p ?t))
                       (not (= ?s ?t)))
    :effect (and (not (occupies ?t ?s)) (not (mobilized ?t ?s)) (not (insurgency ?p ?t))))
  ; 0874 withdraw, from a country whose street is calm: once the shooting has stopped, or
  ; under fire, driven by an insurgency or by the Security Council. The army goes home
  (:action withdraw
    :parameters (?s ?t - country ?p - group)
    :precondition (and (occupies ?s ?t) (population-of ?p ?t)
                       (not (discontent ?p ?t))
                       (or (not (in-conflict ?s ?t)) (insurgency ?p ?s) (resolution ?s))
                       (not (= ?s ?t)))
    :effect (and (not (occupies ?s ?t)) (not (mobilized ?s ?t)) (not (insurgency ?p ?s))
                 (not (resolution ?s))))
  ; 0874 withdraw from a country whose street is not: its grievance goes with the army
  (:action withdraw-relief
    :parameters (?s ?t - country ?p - group)
    :precondition (and (occupies ?s ?t) (population-of ?p ?t)
                       (discontent ?p ?t)
                       (or (not (in-conflict ?s ?t)) (insurgency ?p ?s) (resolution ?s))
                       (not (= ?s ?t)))
    :effect (and (not (insurgency ?p ?s)) (not (resolution ?s))
                 (not (occupies ?s ?t)) (not (mobilized ?s ?t))
                 (not (discontent ?p ?t))))

  ;; --- talks and settlements ----------------------------------------------------------------
  ; 036 agree to meet: a meeting between countries on neutral terms opens a channel
  (:action summit
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (talks ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))
  ; 046 negotiate: talks on a tense pair
  (:action consult
    :parameters (?s ?t - country)
    :precondition (and (not (talks ?s ?t))
                       (tense ?s ?t) (not (= ?s ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))
  ; 045 mediate: a third party reopens talks under hostility. It is at odds with neither
  ; side, neutral to or trading with each, and trades with at least one
  (:action mediate
    :parameters (?m ?s ?t - country)
    :precondition (and (not (talks ?s ?t))
                       (hostile ?s ?t) (not (= ?s ?t))
                       (or (neutral ?m ?s) (partners ?m ?s))
                       (not (hostile ?m ?s)) (not (in-conflict ?m ?s))
                       (or (neutral ?m ?t) (partners ?m ?t))
                       (not (hostile ?m ?t)) (not (in-conflict ?m ?t))
                       (or (partners ?m ?s) (partners ?m ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))
  ; 045 mediate: the same in open war, on the same terms
  (:action mediate-conflict
    :parameters (?m ?s ?t - country)
    :precondition (and (not (talks ?s ?t))
                       (in-conflict ?s ?t) (not (= ?s ?t))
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
  ; 0871 ceasefire: war to hostility, through talks. At least one side is hurting, or the
  ; Council demands it. Both stand down their fronts, and the truce holds until it is broken
  (:action ceasefire
    :parameters (?s ?t - country)
    :precondition (and (or (< (economy ?s) (stalemate)) (< (economy ?t) (stalemate))
                           (resolution ?s) (resolution ?t))
                       (in-conflict ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (not (mobilized ?s ?t)) (not (mobilized ?t ?s))
                 (truce ?s ?t) (truce ?t ?s)
                 (detente ?s ?t) (detente ?t ?s)
                 (hostile ?s ?t) (hostile ?t ?s)
                 (not (in-conflict ?s ?t)) (not (in-conflict ?t ?s))
                 (not (initiated ?s ?t)) (not (initiated ?t ?s))))
  ; 087 de-escalate: hostile to tense, through talks, by a country with no sanctions on the
  ; other. Not while either arms a militia against the other, cuts its gas or holds its citizens;
  ; land and ports taken in a war can wait for the talks that follow
  (:action deescalate
    :parameters (?s ?t - country)
    :precondition (and (not (proxies ?s ?t)) (not (proxies ?t ?s))
                       (not (energy-cut ?s ?t)) (not (energy-cut ?t ?s))
                       (not (detained ?s ?t)) (not (detained ?t ?s))
                       (hostile ?s ?t) (talks ?s ?t)
                       (not (sanctions ?s ?t)) (not (= ?s ?t)))
    :effect (and (detente ?s ?t) (detente ?t ?s)
                 (tense ?s ?t) (tense ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))))
  ; 085 ease sanctions: the same by one that has, on the same terms, and lifts
  ; them; over enrichment there is the accord instead
  (:action deescalate-relief
    :parameters (?s ?t - country ?p - group)
    :precondition (and (not (enriching ?t))
                       (not (proxies ?s ?t)) (not (proxies ?t ?s))
                       (not (energy-cut ?s ?t)) (not (energy-cut ?t ?s))
                       (not (detained ?s ?t)) (not (detained ?t ?s))
                       (hostile ?s ?t) (talks ?s ?t)
                       (sanctions ?s ?t) (population-of ?p ?t)
                       (not (= ?s ?t)))
    :effect (and (detente ?s ?t) (detente ?t ?s)
                 (tense ?s ?t) (tense ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))
  ; 050 diplomatic cooperation: tense to neutral, through talks; open demands are dropped. Not
  ; while either still holds the other's land or citizens, arms a militia against it, or cuts
  ; its gas or its ports; after a war the way there is the peace treaty
  (:action negotiate
    :parameters (?s ?t - country)
    :precondition (and (not (occupies ?s ?t)) (not (occupies ?t ?s))
                       (not (detained ?s ?t)) (not (detained ?t ?s))
                       (not (proxies ?s ?t)) (not (proxies ?t ?s))
                       (not (energy-cut ?s ?t)) (not (energy-cut ?t ?s))
                       (not (blockades ?s ?t)) (not (blockades ?t ?s))
                       (not (truce ?s ?t))
                       (tense ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (detente ?s ?t) (detente ?t ?s)
                 (neutral ?s ?t) (neutral ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (demanded ?s ?t)) (not (demanded ?t ?s))))
  ; 080 yield: meet an open demand on a tense pair. No talks are needed: a point of
  ; economy buys the peace. Nobody yields unpressed: ?t is stronger, or has something on ?s.
  ; The gas flows again and the detained go home, but land, ports and militias take more than
  ; this, and so does the end of a war
  (:action concede-demand
    :parameters (?s ?t - country)
    :precondition (and (not (occupies ?s ?t)) (not (occupies ?t ?s))
                       (not (blockades ?s ?t)) (not (blockades ?t ?s))
                       (not (proxies ?s ?t)) (not (proxies ?t ?s))
                       (not (energy-cut ?s ?t)) (not (detained ?s ?t)) (not (truce ?s ?t))
                       (or (mobilized ?t ?s) (sanctions ?t ?s) (energy-cut ?t ?s)
                           (detained ?t ?s) (> (economy ?t) (economy ?s)))
                       (tense ?s ?t) (demanded ?t ?s)
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (detente ?s ?t) (detente ?t ?s)
                 (neutral ?s ?t) (neutral ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (demanded ?t ?s))
                 (not (energy-cut ?t ?s)) (not (detained ?t ?s))
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))
  ; 080 yield: the same under hostility, one rung down
  (:action concede-under-duress
    :parameters (?s ?t - country)
    :precondition (and (or (mobilized ?t ?s) (sanctions ?t ?s) (energy-cut ?t ?s)
                           (detained ?t ?s) (> (economy ?t) (economy ?s)))
                       (hostile ?s ?t) (demanded ?t ?s)
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (detente ?s ?t) (detente ?t ?s)
                 (tense ?s ?t) (tense ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (demanded ?t ?s))
                 (not (energy-cut ?t ?s)) (not (detained ?t ?s))
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))
  ; 087 de-escalate: the street ends the war. The protests go on
  (:action yield-to-pressure
    :parameters (?g ?t - country ?p - group)
    :precondition (and (in-conflict ?g ?t)
                       (population-of ?p ?g) (protesting ?p ?g)
                       (not (= ?g ?t)))
    :effect (and (truce ?g ?t) (truce ?t ?g)
                 (detente ?g ?t) (detente ?t ?g)
                 (not (mobilized ?g ?t)) (not (mobilized ?t ?g))
                 (hostile ?g ?t) (hostile ?t ?g)
                 (not (in-conflict ?g ?t)) (not (in-conflict ?t ?g))
                 (not (initiated ?g ?t)) (not (initiated ?t ?g))))
  ; 0874 surrender: an empty chest ends the war; both fronts stand down
  (:action surrender
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (<= (economy ?s) (exhaustion))
                       (not (= ?s ?t)))
    :effect (and (truce ?s ?t) (truce ?t ?s)
                 (detente ?s ?t) (detente ?t ?s)
                 (hostile ?s ?t) (hostile ?t ?s)
                 (not (in-conflict ?s ?t)) (not (in-conflict ?t ?s))
                 (not (mobilized ?s ?t)) (not (mobilized ?t ?s))
                 (not (initiated ?s ?t)) (not (initiated ?t ?s))))

  ;; --- aid, trade and alliances -------------------------------------------------------------
  ; 071 economic aid: the first gift, between neutrals, makes them partners. Nobody gives to
  ; a much richer country, nor out of its own ruins
  (:action provide-aid
    :parameters (?s ?t - country)
    :precondition (and (not (war-torn ?s))
                       (> (+ (economy ?s) (aid-reach)) (economy ?t))
                       (neutral ?s ?t) (not (partners ?s ?t))
                       (not (sanctions ?s ?t)) (not (sanctions ?t ?s))
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (aid ?s ?t)
                 (partners ?s ?t) (partners ?t ?s)
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))
  ; 072 military aid: fund a poorer partner's front against ?adv, never one aimed at an ally
  ; or another partner
  (:action sustain-ally
    :parameters (?s ?t ?adv - country)
    :precondition (and (not (resolution ?t))
                       (partners ?s ?t) (mobilized ?t ?adv)
                       (not (allied ?s ?adv)) (not (partners ?s ?adv))
                       (> (economy ?s) (economy ?t))
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t))
                       (not (= ?s ?adv)) (not (= ?t ?adv)))
    :effect (and (aid ?s ?t)
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))
  ; 072 military aid: put a poorer, threatened ally on a war footing
  (:action arm-ally
    :parameters (?s ?t ?adv - country)
    :precondition (and (not (resolution ?t))
                       (allied ?s ?t) (not (mobilized ?t ?adv))
                       (not (allied ?s ?adv))
                       (or (hostile ?t ?adv) (in-conflict ?t ?adv))
                       (> (economy ?s) (economy ?t))
                       (>= (economy ?s) (spare-point))
                       (not (= ?s ?t)) (not (= ?t ?adv)) (not (= ?s ?adv)))
    :effect (and (mobilized ?t ?adv)
                 (decrease (economy ?s) (tribute))))
  ; 072 military aid: the same for a trade partner with no treaty, on the same terms; not for
  ; one that has massacred the giver's people
  (:action arm-partner
    :parameters (?s ?t ?adv - country)
    :precondition (and (not (atrocities ?t ?s))
                       (not (resolution ?t))
                       (partners ?s ?t) (not (allied ?s ?t))
                       (not (mobilized ?t ?adv))
                       (not (allied ?s ?adv)) (not (partners ?s ?adv))
                       (not (hostile ?s ?t)) (not (in-conflict ?s ?t))
                       (or (hostile ?t ?adv) (in-conflict ?t ?adv))
                       (> (economy ?s) (economy ?t))
                       (>= (economy ?s) (spare-point))
                       (not (= ?s ?t)) (not (= ?t ?adv)) (not (= ?s ?adv)))
    :effect (and (mobilized ?t ?adv)
                 (decrease (economy ?s) (tribute))))
  ; 023 appeal for aid: a country facing an enemy ?adv asks a third for support, one
  ; that is not itself in ruins, nor the enemy's ally, and does not help it yet
  (:action appeal-for-support
    :parameters (?s ?t ?adv - country)
    :precondition (and (not (allied ?t ?adv))
                       (not (war-torn ?t)) (not (aid ?t ?s))
                       (or (hostile ?s ?adv) (in-conflict ?s ?adv))
                       (not (appealed ?s ?t))
                       (not (hostile ?s ?t)) (not (in-conflict ?s ?t))
                       (not (= ?s ?t)) (not (= ?t ?adv)) (not (= ?s ?adv)))
    :effect (appealed ?s ?t))
  ; 071 economic aid: the appeal is met, on a tense pair too
  (:action answer-appeal
    :parameters (?s ?t - country)
    :precondition (and (not (war-torn ?s))
                       (> (+ (economy ?s) (aid-reach)) (economy ?t))
                       (appealed ?t ?s)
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
  ; 061 cooperate economically: neutrals become trade partners; not across sanctions
  (:action forge-ties
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (partners ?s ?t))
                       (not (sanctions ?s ?t)) (not (sanctions ?t ?s))
                       (not (= ?s ?t)))
    :effect (and (partners ?s ?t) (partners ?t ?s)))
  ; 160 reduce relations: a partnership wound down once relations sour, by either side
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
  ; 160 reduce relations: leave an ally with whom relations have soured for a stronger
  ; trade partner; not an ally at war, nor for its enemy
  (:action defect-to
    :parameters (?a ?b ?c - country)
    :precondition (and (not (neutral ?a ?b))
                       (not (hostile ?b ?c)) (not (in-conflict ?b ?c))
                       (forall (?x - country) (or (= ?x ?a) (not (in-conflict ?b ?x))))
                       (allied ?a ?b) (not (allied ?a ?c))
                       (not (fresh-alliance ?a ?b))
                       (partners ?a ?c) (neutral ?a ?c)
                       (> (economy ?c) (economy ?b))
                       (not (= ?a ?b)) (not (= ?a ?c)) (not (= ?b ?c)))
    :effect (and (not (allied ?a ?b)) (not (allied ?b ?a))
                 (allied ?a ?c) (allied ?c ?a)
                 (fresh-alliance ?a ?c) (fresh-alliance ?c ?a)))
  ; 160 reduce relations: end an alliance that relations no longer bear; not one at war
  (:action renounce-alliance
    :parameters (?a ?b - country)
    :precondition (and (forall (?x - country) (or (= ?x ?a) (not (in-conflict ?b ?x))))
                       (allied ?a ?b) (not (= ?a ?b))
                       (not (fresh-alliance ?a ?b))
                       (or (tense ?a ?b) (hostile ?a ?b)
                           (in-conflict ?a ?b)))
    :effect (and (not (allied ?a ?b)) (not (allied ?b ?a))))
  ; 060 material cooperation (the codebook has no code for it): a country at peace rebuilds.
  ; Once in a telling, which spans weeks: more takes fund-reconstruction
  (:action recover
    :parameters (?c - country)
    :precondition (and (not (recovering ?c))
                       (forall (?x - country) (not (in-conflict ?c ?x)))
                       (<= (economy ?c) (capacity-ceiling)))
    :effect (and (recovering ?c)
                 (increase (economy ?c) (recovery-rate))))

  ; 071 economic aid: pay for rebuilding a poorer country once its war has stopped and
  ; its ports are open, unless its leaders are wanted by the court. The donor gains a partner
  (:action fund-reconstruction
    :parameters (?s ?t - country ?p - group)
    :precondition (and (forall (?x - country) (not (blockades ?x ?t)))
                       (war-torn ?t) (population-of ?p ?t) (neutral ?s ?t)
                       (forall (?x - country) (not (in-conflict ?t ?x)))
                       (not (warrants ?t))
                       (not (sanctions ?s ?t)) (not (sanctions ?t ?s))
                       (>= (economy ?s) (spare-point)) (> (economy ?s) (economy ?t)) (not (= ?s ?t)))
    :effect (and (not (war-torn ?t)) (not (in-need ?p ?t))
                 (forall (?x - country) (not (seeking-refuge ?p ?x)))
                 (aid ?s ?t) (partners ?s ?t) (partners ?t ?s)
                 (decrease (economy ?s) (light-toll))
                 (increase (economy ?t) (heavy-toll))))

  ;; --- energy -------------------------------------------------------------------------------
  ; 163 embargo: a supplier shuts the pipeline to a country that depends on it. The buyer's
  ; people are cold and angry, and the seller loses the revenue
  (:action cut-energy
    :parameters (?s ?t - country ?p - group)
    :precondition (and (dependent ?t ?s) (partners ?s ?t) (population-of ?p ?t)
                       (or (tense ?s ?t) (hostile ?s ?t))
                       (not (energy-cut ?s ?t)) (not (detente ?s ?t)))
    :effect (and (energy-cut ?s ?t) (discontent ?p ?t)
                 (decrease (economy ?t) (light-toll))
                 (decrease (economy ?s) (light-toll))))
  ; 085 ease an embargo: the gas flows again, settled in talks
  (:action restore-energy
    :parameters (?s ?t - country)
    :precondition (and (energy-cut ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (not (energy-cut ?s ?t))
                 (increase (economy ?t) (light-toll))
                 (increase (economy ?s) (light-toll))))
  ; 061 cooperate economically: ?t buys from ?x instead. Dearer, but ?s has lost its lever
  ; and its customer
  (:action diversify-supply
    :parameters (?t ?x ?s - country)
    :precondition (and (dependent ?t ?s) (or (tense ?t ?s) (hostile ?t ?s))
                       (neutral ?t ?x) (partners ?t ?x)
                       (not (= ?t ?x)) (not (= ?x ?s)) (not (= ?t ?s)))
    :effect (and (not (dependent ?t ?s)) (not (energy-cut ?s ?t))
                 (decrease (economy ?t) (light-toll))
                 (decrease (economy ?s) (light-toll))
                 (increase (economy ?x) (light-toll))))

  ;; --- judging a war ------------------------------------------------------------------------
  ; 1123 accuse of aggression: a neutral turns against a country at war. Not against the victim on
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
  ; 093 investigate military action: a formal inquiry into the aggressor on record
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
  ; 141 demonstrate; not under martial law
  (:action protest
    :parameters (?p - group ?g - country)
    :precondition (and (not (uprising ?p ?g))
                       (not (protesting ?p ?g)) (not (martial-law ?g))
                       (population-of ?p ?g) (discontent ?p ?g))
    :effect (protesting ?p ?g))
  ; 175 repression of the protest
  (:action crackdown
    :parameters (?g - country ?p - group)
    :precondition (protesting ?p ?g)
    :effect (and (repressed ?p ?g) (not (protesting ?p ?g))))
  ; 083 accede to demands for political reform: the protests and the grievance end
  (:action concede
    :parameters (?g - country ?p - group)
    :precondition (and (protesting ?p ?g) (not (uprising ?p ?g)))
    :effect (and (reformed ?g) (not (rolled-back ?g))
                 (not (protesting ?p ?g))
                 (not (discontent ?p ?g))))
  ; 034 express intent to reform: words alone pause the protests; the grievance stays
  (:action promise-reforms
    :parameters (?g - country ?p - group)
    :precondition (protesting ?p ?g)
    :effect (not (protesting ?p ?g)))
  ; 145 violent protest: under standing repression, protest becomes an uprising
  (:action rise-up
    :parameters (?p - group ?g - country)
    :precondition (and (population-of ?p ?g) (protesting ?p ?g)
                       (repressed ?p ?g))
    :effect (and (uprising ?p ?g)
                 (not (protesting ?p ?g))))
  ; 175 repression of the uprising; the grievance stays
  (:action crush-uprising
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (uprising ?p ?g))
    :effect (and (repressed ?p ?g)
                 (not (uprising ?p ?g))
                 (decrease (economy ?g) (light-toll))))
  ; 0831 accede to a change in leadership: the uprising wins, and a new leadership reforms
  (:action government-falls
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (uprising ?p ?g))
    :effect (and (reformed ?g) (not (rolled-back ?g))
                 (not (uprising ?p ?g))
                 (not (discontent ?p ?g))
                 (not (repressed ?p ?g))
                 (decrease (economy ?g) (light-toll))))
  ; 0811 ease restrictions: lift the repression, once the street is quiet without martial law
  (:action ease-repression
    :parameters (?g - country ?p - group)
    :precondition (and (not (martial-law ?g))
                       (population-of ?p ?g) (repressed ?p ?g)
                       (not (protesting ?p ?g)) (not (uprising ?p ?g)))
    :effect (not (repressed ?p ?g)))
  ; 1721 restrict political freedoms: the reforms are rolled back. Sanctions lifted for
  ; them may come back
  (:action backslide
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (reformed ?g))
    :effect (and (rolled-back ?g)
                 (not (reformed ?g))
                 (discontent ?p ?g)))

  ; 1724 impose martial law: the street is emptied at once, protest and uprising alike. The
  ; grievance stays, and the economy pays double
  (:action impose-martial-law
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (not (martial-law ?g))
                       (or (protesting ?p ?g) (uprising ?p ?g)))
    :effect (and (martial-law ?g)
                 (not (protesting ?p ?g)) (not (uprising ?p ?g))
                 (decrease (economy ?g) (heavy-toll))))
  ; 0814 ease martial law: business reopens, and so does the street
  (:action lift-martial-law
    :parameters (?g - country)
    :precondition (martial-law ?g)
    :effect (and (not (martial-law ?g))
                 (increase (economy ?g) (light-toll))))

  ;; --- below the threshold of war -----------------------------------------------------------
  ; 176 attack cybernetically: networks go down, at a cost to the economy. Nobody has
  ; claimed it
  (:action cyber-attack
    :parameters (?s ?t - country)
    :precondition (and (not (detente ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t) (in-conflict ?s ?t))
                       (not (deniable ?s ?t)) (not (= ?s ?t)))
    :effect (and (deniable ?s ?t)
                 (decrease (economy ?t) (light-toll))))
  ; 112 accuse: the victim names who did it. It ends any detente, moves the pair a rung
  ; towards hostility, and leaves a demand for redress
  (:action attribute-attack
    :parameters (?t ?s - country)
    :precondition (and (deniable ?s ?t) (not (in-conflict ?s ?t)) (not (= ?s ?t)))
    :effect (and (not (deniable ?s ?t)) (demanded ?t ?s)
                 (not (detente ?s ?t)) (not (detente ?t ?s))
                 (when (neutral ?s ?t)
                       (and (tense ?s ?t) (tense ?t ?s)
                            (not (neutral ?s ?t)) (not (neutral ?t ?s))))
                 (when (tense ?s ?t)
                       (and (hostile ?s ?t) (hostile ?t ?s)
                            (not (tense ?s ?t)) (not (tense ?t ?s))))))
  ; 072 military aid, to a militia inside the other country; not inside a major power or an ally
  (:action arm-proxies
    :parameters (?s ?t - country)
    :precondition (and (not (major-power ?t)) (not (allied ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t))
                       (not (proxies ?s ?t)) (not (detente ?s ?t))
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (proxies ?s ?t)
                 (decrease (economy ?s) (light-toll))))
  ; 180 unconventional violence: the militia strikes, and any talks collapse. Its patron can
  ; deny it
  (:action proxy-attack
    :parameters (?s ?t - country ?p - group)
    :precondition (and (not (detente ?s ?t))
                       (proxies ?s ?t) (population-of ?p ?t)
                       (not (in-conflict ?s ?t)) (not (deniable ?s ?t)) (not (= ?s ?t)))
    :effect (and (deniable ?s ?t) (discontent ?p ?t)
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (decrease (economy ?t) (light-toll))))
  ; 1622 stop military assistance: the militia is given up in talks. Until then ?t neither
  ; steps down nor lifts its sanctions
  (:action drop-proxies
    :parameters (?s ?t - country)
    :precondition (and (proxies ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (not (proxies ?s ?t))
                 (when (not (in-conflict ?s ?t)) (and (detente ?s ?t) (detente ?t ?s)))))
  ; 173 arrest, detain: the other's citizens, as something to trade. Business between the two
  ; stops
  (:action detain-nationals
    :parameters (?s ?t - country)
    :precondition (and (or (tense ?s ?t) (hostile ?s ?t))
                       (not (detained ?s ?t)) (not (detente ?s ?t)) (not (= ?s ?t)))
    :effect (and (detained ?s ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))))
  ; 0841 release persons: both sides' prisoners go home, and ?t releases funds to ?s for
  ; it. It settles nothing else, so it leaves no detente
  (:action swap-prisoners
    :parameters (?s ?t - country)
    :precondition (and (detained ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (not (detained ?s ?t)) (not (detained ?t ?s))
                 (decrease (economy ?t) (tribute))
                 (increase (economy ?s) (tribute))))

  ;; --- a disputed nuclear programme ---------------------------------------------------------
  ; 128 defy norms: a country under sanctions enriches well past what it did before and shuts
  ; out the inspectors. It has something to trade, and something to be bombed. Any detente it
  ; had is over, an accord's too: threats and sanctions may come back
  (:action step-up-enrichment
    :parameters (?c ?t - country)
    :precondition (and (nuclear-programme ?c) (sanctions ?t ?c) (not (enriching ?c))
                       (not (= ?c ?t)))
    :effect (and (enriching ?c) (not (inspected ?c))
                 (forall (?x - country) (and (not (detente ?c ?x)) (not (detente ?x ?c))))
                 (decrease (economy ?c) (light-toll))))
  ; 0862 receive inspectors (the IAEA's): an accord needs them. They are no shield
  (:action admit-inspectors
    :parameters (?c - country)
    :precondition (and (nuclear-programme ?c) (not (inspected ?c)))
    :effect (inspected ?c))
  ; 057 sign formal agreement: verified limits against the end of ?s's sanctions
  (:action sign-nuclear-accord
    :parameters (?s ?t - country ?p - group)
    :precondition (and (nuclear-programme ?t) (enriching ?t) (inspected ?t)
                       (not (in-conflict ?s ?t))
                       (sanctions ?s ?t) (talks ?s ?t) (population-of ?p ?t)
                       (not (= ?s ?t)))
    :effect (and (not (enriching ?t)) (not (sanctions ?s ?t)) (not (discontent ?p ?t))
                 (not (resolution ?t))
                 (detente ?s ?t) (detente ?t ?s)
                 (when (hostile ?s ?t)
                       (and (tense ?s ?t) (tense ?t ?s)
                            (not (hostile ?s ?t)) (not (hostile ?t ?s))))
                 (increase (economy ?t) (light-toll))))
  ; 195 aerial weapons: one raid on the enrichment site, short of war. The programme is set
  ; back; the inspectors, if any, leave; talks end, and the target masses its forces
  (:action bomb-facility
    :parameters (?s ?t - country)
    :precondition (and (enriching ?t) (hostile ?s ?t)
                       (strike-reach ?s) (not (detente ?s ?t))
                       (or (not (major-power ?s)) (revisionist ?s) (sanctions ?s ?t))
                       (>= (economy ?s) (strike-chest)) (not (= ?s ?t)))
    :effect (and (not (enriching ?t)) (not (inspected ?t)) (mobilized ?t ?s)
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (decrease (economy ?s) (light-toll))
                 (decrease (economy ?t) (light-toll))))

  ;; --- blockade -----------------------------------------------------------------------------
  ; 191 impose blockade: massed forces close the ports and roads of ?t. Its economy pays
  ; double and its people go short. It takes the stronger side, and one
  ; that is not itself occupied
  (:action blockade
    :parameters (?s ?t - country ?p - group)
    :precondition (and (or (hostile ?s ?t) (in-conflict ?s ?t)) (mobilized ?s ?t)
                       (or (adjacent ?s ?t) (strike-reach ?s))
                       (or (not (major-power ?s)) (revisionist ?s) (sanctions ?s ?t))
                       (not (blockades ?s ?t)) (not (occupies ?t ?s)) (not (detente ?s ?t))
                       (population-of ?p ?t)
                       (>= (economy ?s) (campaign-chest))
                       (>= (economy ?s) (economy ?t)) (not (= ?s ?t)))
    :effect (and (blockades ?s ?t) (in-need ?p ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?s) (light-toll))
                 (decrease (economy ?t) (heavy-toll))))
  ; 074 provide military protection: a major power takes ships through, for a partner or an
  ; ally. The blockade is broken, and ?m is a rung nearer a war of its own
  (:action escort-shipping
    :parameters (?m ?s ?t - country)
    :precondition (and (blockades ?s ?t) (major-power ?m)
                       (or (partners ?m ?t) (allied ?m ?t)) (not (allied ?m ?s))
                       (not (= ?m ?s)) (not (= ?m ?t)) (not (= ?s ?t)))
    :effect (and (not (blockades ?s ?t))
                 (not (detente ?m ?s)) (not (detente ?s ?m))
                 (when (neutral ?m ?s)
                       (and (tense ?m ?s) (tense ?s ?m)
                            (not (neutral ?m ?s)) (not (neutral ?s ?m))))
                 (when (tense ?m ?s)
                       (and (hostile ?m ?s) (hostile ?s ?m)
                            (not (tense ?m ?s)) (not (tense ?s ?m))))
                 (decrease (economy ?m) (light-toll))
                 (increase (economy ?t) (light-toll))))
  ; 0872 ease military blockade: through talks, because the Council demands it, or because
  ; peacekeepers hold the line
  (:action ease-blockade
    :parameters (?s ?t - country ?p - group)
    :precondition (and (blockades ?s ?t) (population-of ?p ?t)
                       (or (talks ?s ?t) (resolution ?s) (peacekeepers ?t ?s)) (not (= ?s ?t)))
    :effect (and (not (blockades ?s ?t)) (not (in-need ?p ?t))
                 (forall (?x - country) (not (seeking-refuge ?p ?x)))
                 (not (resolution ?s))
                 (increase (economy ?t) (light-toll))))

  ;; --- the people in a war ------------------------------------------------------------------
  ; 193 fight with small arms: the people of an occupied country take up arms. They tie the
  ; occupier down: it can take no tribute, and may be driven out
  (:action resist-occupation
    :parameters (?p - group ?s ?t - country)
    :precondition (and (occupies ?s ?t) (population-of ?p ?t) (discontent ?p ?t)
                       (not (insurgency ?p ?s)) (not (= ?s ?t)))
    :effect (and (insurgency ?p ?s)
                 (decrease (economy ?s) (light-toll))))
  ; 0233 appeal for humanitarian aid: people flee to the border of a neighbour that is no
  ; enemy, and ask to be let in
  (:action seek-refuge
    :parameters (?p - group ?h ?g - country)
    :precondition (and (not (blockades ?h ?g)) (not (atrocities ?h ?g)) (not (truce ?g ?h))
                       (in-need ?p ?g) (population-of ?p ?g) (adjacent ?g ?h)
                       (not (seeking-refuge ?p ?h)) (not (turned-away ?p ?h))
                       (not (hostile ?g ?h)) (not (in-conflict ?g ?h))
                       (not (occupies ?h ?g)) (not (= ?g ?h)))
    :effect (seeking-refuge ?p ?h))
  ; 073 humanitarian aid: the neighbour opens its border, and pays for it
  (:action take-in-refugees
    :parameters (?h - country ?p - group ?g - country)
    :precondition (and (seeking-refuge ?p ?h) (population-of ?p ?g) (not (= ?g ?h)))
    :effect (and (forall (?x - country) (not (seeking-refuge ?p ?x))) (not (in-need ?p ?g))
                 (decrease (economy ?h) (light-toll))))
  ; 1223 reject a request for humanitarian aid: it does not, and relations sour
  (:action turn-back-refugees
    :parameters (?h - country ?p - group ?g - country)
    :precondition (and (seeking-refuge ?p ?h) (population-of ?p ?g) (not (= ?g ?h)))
    :effect (and (not (seeking-refuge ?p ?h)) (turned-away ?p ?h)
                 (when (neutral ?g ?h)
                       (and (tense ?g ?h) (tense ?h ?g)
                            (not (neutral ?g ?h)) (not (neutral ?h ?g))))))
  ; 0863 allow humanitarian access: whoever fights, holds or blockades the country opens a
  ; corridor
  (:action allow-relief
    :parameters (?s ?t - country ?p - group)
    :precondition (and (in-need ?p ?t) (population-of ?p ?t) (not (relief-access ?t))
                       (or (and (in-conflict ?s ?t) (mobilized ?s ?t))
                           (occupies ?s ?t) (blockades ?s ?t))
                       (not (= ?s ?t)))
    :effect (relief-access ?t))
  ; 073 humanitarian aid, by the agency: through a corridor, or once a truce has opened the
  ; roads and nobody blockades them. People who are fed and housed are quieter, and no longer
  ; wait at a border
  (:action deliver-relief
    :parameters (?u - body ?p - group ?t - country)
    :precondition (and (relief-agency ?u) (in-need ?p ?t) (population-of ?p ?t)
                       (or (relief-access ?t)
                           (and (exists (?x - country) (truce ?t ?x))
                                (forall (?x - country) (not (blockades ?x ?t))))))
    :effect (and (not (in-need ?p ?t)) (not (discontent ?p ?t))
                 (forall (?x - country) (not (seeking-refuge ?p ?x)))))

  ;; --- before the world ---------------------------------------------------------------------
  ; 114 complain officially: put a draft before the Security Council, on a war started, an
  ; occupation, a blockade, an atrocity or a nuclear programme
  (:action table-resolution
    :parameters (?s ?t - country)
    :precondition (and (exists (?u - body) (council ?u))
                       (or (enriching ?t)
                           (exists (?v - country)
                                   (or (initiated ?t ?v) (occupies ?t ?v)
                                       (blockades ?t ?v) (atrocities ?t ?v))))
                       (not (tabled ?s ?t)) (not (resolution ?t)) (not (vetoed ?t))
                       (not (allied ?s ?t)) (not (= ?s ?t)))
    :effect (tabled ?s ?t))
  ; 129 veto: a permanent member shields itself, an ally or a partner, and sours its
  ; relations with the sponsor
  (:action veto
    :parameters (?m ?s ?t - country)
    :precondition (and (tabled ?s ?t) (permanent-member ?m)
                       (or (= ?m ?t) (allied ?m ?t) (partners ?m ?t))
                       (not (= ?m ?s)) (not (= ?s ?t)))
    :effect (and (vetoed ?t) (not (tabled ?s ?t))
                 (when (neutral ?m ?s)
                       (and (tense ?m ?s) (tense ?s ?m)
                            (not (neutral ?m ?s)) (not (neutral ?s ?m))))))
  ; 105 demand that the target yields: the Council adopts the draft. Nobody may arm ?t any
  ; more, and anyone may sanction it. Never on a permanent member, which would veto it
  (:action adopt-resolution
    :parameters (?u - body ?t ?s - country)
    :precondition (and (council ?u) (tabled ?s ?t) (not (permanent-member ?t))
                       (not (= ?s ?t)))
    :effect (and (resolution ?t) (not (tabled ?s ?t))))
  ; 074 provide peacekeeping: a UN force on the line of a truce, on ?s's side, while the
  ; detente lasts. As long as it is there the war is not reopened
  (:action deploy-peacekeepers
    :parameters (?u - body ?s ?t - country)
    :precondition (and (detente ?s ?t)
                       (council ?u) (truce ?s ?t) (adjacent ?s ?t)
                       (not (peacekeepers ?s ?t)) (not (= ?s ?t)))
    :effect (peacekeepers ?s ?t))
  ; 1661 expel peacekeepers: the host sends them away, and the detente goes with them
  (:action expel-peacekeepers
    :parameters (?s ?t - country)
    :precondition (and (peacekeepers ?s ?t) (not (= ?s ?t)))
    :effect (and (not (peacekeepers ?s ?t))
                 (not (detente ?s ?t)) (not (detente ?t ?s))))
  ; 115 charges at an international court: arrest warrants for an atrocity, where the victim
  ; has accepted the court or the Council has acted. With its leaders wanted, a country gets
  ; no peace treaty, no reconstruction money and no end to its sanctions
  (:action issue-warrants
    :parameters (?u - body ?s ?t - country)
    :precondition (and (court ?u) (atrocities ?s ?t) (not (warrants ?s))
                       (or (court-reach ?t) (resolution ?s)) (not (= ?s ?t)))
    :effect (warrants ?s))
  ; 063 judicial cooperation: a country that is under sanctions or has reformed hands the
  ; suspects over. Its own people resent it
  (:action hand-over-suspects
    :parameters (?s - country ?u - body ?t - country ?p - group)
    :precondition (and (warrants ?s) (court ?u) (atrocities ?s ?t) (population-of ?p ?s)
                       (or (reformed ?s)
                           (exists (?x - country) (sanctions ?x ?s)))
                       (not (= ?s ?t)))
    :effect (and (not (warrants ?s)) (not (atrocities ?s ?t))
                 (discontent ?p ?s)))

  ;; --- after a truce ------------------------------------------------------------------------
  ; 196 violate ceasefire: the war is reopened where no peacekeepers stand, by a side that has
  ; massed its forces again and is a revisionist or has land or a port to win back; not on a
  ; country that has nothing left. It is the aggressor now
  (:action break-truce
    :parameters (?s ?t - country ?p - group)
    :precondition (and (> (economy ?t) (exhaustion))
                       (truce ?s ?t) (hostile ?s ?t) (mobilized ?s ?t)
                       (or (adjacent ?s ?t) (strike-reach ?s))
                       (or (revisionist ?s) (occupies ?t ?s) (blockades ?t ?s))
                       (not (peacekeepers ?s ?t)) (not (peacekeepers ?t ?s))
                       (population-of ?p ?t)
                       (>= (economy ?s) (war-chest)) (not (= ?s ?t)))
    :effect (and (in-conflict ?s ?t) (in-conflict ?t ?s)
                 (initiated ?s ?t) (war-torn ?t) (discontent ?p ?t)
                 (not (truce ?s ?t)) (not (truce ?t ?s))
                 (not (detente ?s ?t)) (not (detente ?t ?s))
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?s) (heavy-toll))
                 (decrease (economy ?t) (heavy-toll))))
  ; 057 sign formal agreement: the truce becomes a peace. No land or citizens are held, no
  ; port or pipeline closed, no militia armed and no leader wanted; fronts, demands and
  ; peacekeepers go
  (:action sign-peace-treaty
    :parameters (?s ?t - country)
    :precondition (and (not (proxies ?s ?t)) (not (proxies ?t ?s))
                       (not (energy-cut ?s ?t)) (not (energy-cut ?t ?s))
                       (not (detained ?s ?t)) (not (detained ?t ?s))
                       (truce ?s ?t) (talks ?s ?t)
                       (or (hostile ?s ?t) (tense ?s ?t))
                       (not (occupies ?s ?t)) (not (occupies ?t ?s))
                       (not (blockades ?s ?t)) (not (blockades ?t ?s))
                       (not (warrants ?s)) (not (warrants ?t)) (not (= ?s ?t)))
    :effect (and (neutral ?s ?t) (neutral ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (truce ?s ?t)) (not (truce ?t ?s))
                 (detente ?s ?t) (detente ?t ?s)
                 (not (demanded ?s ?t)) (not (demanded ?t ?s))
                 (not (mobilized ?s ?t)) (not (mobilized ?t ?s))
                 (not (peacekeepers ?s ?t)) (not (peacekeepers ?t ?s))
                 (not (resolution ?s)) (not (resolution ?t)))))
