;; Paper Walls, the last weeks: what can happen in Zelmava, an invented police state, in the
;; autumn of 1989. The state governs by paper, so the story runs through one file: report 4471
;; on an archivist's desk, about a neighbour's parcel. Who files, burns, leaks or sells what is
;; written there decides who is watched, who is arrested, and what happens at the border gate.
;;
;; No action encodes a path: each states what it needs and what it leaves. No one is clean:
;; every brave act costs its actor something, and every cowardly one protects something.
;;
;; Two numbers. `unrest` is how many reasons people have to be in the street: a crowd needs 3,
;; a strike 4. `attention` is how far the Service has noticed someone: at 2 it turns the
;; dissident's name on a list into a raid, and past 3 he no longer dares. For the archivist it
;; is only a cost: a gap in the register is questioned whether or not she has been noticed.
(define (domain paper-walls)
  (:requirements :strips :typing :negative-preconditions :disjunctive-preconditions
                 :numeric-fluents :conditional-effects)
  (:types agent place - object
          citizen officer informer soldier pastor - agent
          suspect person - citizen              ; a person is a neighbour, not yet a suspect
          archivist dissident - suspect
          commander conscript - soldier)
  (:predicates
    ;; the archivist's desk
    (report-received ?v - archivist ?p - person)
    (knows-parcel ?v - archivist)              ; she has read it: the parcel was medicine
    (filed ?p - person)
    (burned ?p - person)
    (warned ?p - person)
    (household-complete ?v - archivist)        ; the daughter's review closes
    (discrepancy ?v - archivist)               ; the register lists a sheet the shelf lacks
    (shredding-ordered ?v - archivist)
    (files-destroyed ?v - archivist)
    (files-saved ?v - archivist)
    ;; the dossier: who the state watches, and whom it has bought
    (under-observation ?c - citizen)
    (loyal ?k - informer)                      ; he informs from conviction, unpaid
    (willing ?k - informer)                    ; loyal, or owes a report for a receipt
    (informer-exposed ?k - informer)
    (confessed ?k - informer)                  ; it was he who said so
    ;; the dissident
    (has-file ?j - dissident)
    (leaflets-printed ?j - dissident)
    (press-raided ?j - dissident)
    (sheltered ?j - dissident)
    (arrested ?j - dissident)
    (interrogated ?j - dissident)
    (refused ?j - dissident)
    (recanted ?j - dissident)
    (turned ?j - dissident)                    ; signed a commitment to inform
    (released ?j - dissident)                  ; owes the Service nothing more
    (church-pressed ?c - pastor)               ; the bishop has been told to restrain him
    ;; the grey card, the state's exit permit
    (exit-applied ?p - person)
    (exit-granted ?p - person)
    (crossed ?p - person)
    ;; the street
    (leaflets-out ?l - place)
    (vigil-held ?l - place)
    (crowd-at ?l - place)
    (strike-on ?l - place)
    (wavering ?l - place)                      ; the regime: confident, wavering, panicking
    (panicking ?l - place)
    (travel-announced ?l - place)
    ;; the gate
    (garrison-wavers ?l - place)
    (vindictive ?r - officer)
    (orders-requested ?l - place)
    (fire-ordered ?l - place)                  ; by the Service, to the commander
    (ordered-fire ?t - conscript)              ; by the commander, to the conscript
    (unit-safe ?t - conscript)                 ; obeying keeps his unit out of the stockade
    (log-short ?t - conscript)                 ; the gate log is one traveller short
    (disobeyed ?s - soldier)                   ; it is on his record
    (fired-on-crowd ?l - place)
    (stood-down ?l - place)
    (border-open ?l - place))
  (:functions
    (unrest ?l - place)
    (attention ?s - suspect))

  ;; --- the archivist -----------------------------------------------------------------------
  (:action read-file
    :parameters (?v - archivist ?p - person)
    :precondition (and (report-received ?v ?p) (not (knows-parcel ?v))
                       (not (files-destroyed ?v)))
    :effect (knows-parcel ?v))
  ; she may file unread: that is the job. The informer who wrote it is paid
  (:action file-report
    :parameters (?v - archivist ?p - person ?k - informer)
    :precondition (and (report-received ?v ?p) (not (filed ?p)) (not (burned ?p))
                       (not (files-destroyed ?v)))
    :effect (and (filed ?p) (household-complete ?v) (willing ?k)
                 (when (not (crossed ?p)) (under-observation ?p))))
  (:action burn-report
    :parameters (?v - archivist ?p - person)
    :precondition (and (report-received ?v ?p) (knows-parcel ?v) (not (filed ?p))
                       (not (burned ?p)) (not (files-destroyed ?v)))
    :effect (and (burned ?p) (discrepancy ?v)))
  ; retyped from the violet carbon, which stays in the district
  (:action recover-report
    :parameters (?v - archivist ?p - person ?k - informer)
    :precondition (and (burned ?p) (discrepancy ?v) (not (files-destroyed ?v)))
    :effect (and (filed ?p) (not (burned ?p)) (not (discrepancy ?v))
                 (household-complete ?v) (willing ?k)
                 (when (not (crossed ?p)) (under-observation ?p))))
  (:action warn
    :parameters (?v - archivist ?p - person)
    :precondition (and (knows-parcel ?v) (not (warned ?p)) (not (crossed ?p)))
    :effect (and (warned ?p) (increase (attention ?v) 1)))
  ; she cannot see that he has signed: nothing here asks whether he is turned
  (:action leak-file
    :parameters (?v - archivist ?j - dissident)
    :precondition (and (not (has-file ?j)) (not (arrested ?j)) (not (recanted ?j))
                       (not (under-observation ?v)) (not (files-destroyed ?v)))
    :effect (and (has-file ?j) (discrepancy ?v) (increase (attention ?v) 1)))
  ; her own initials are on these sheets too
  (:action shred-files
    :parameters (?v - archivist ?r - officer)
    :precondition (and (shredding-ordered ?v) (not (files-destroyed ?v)) (not (files-saved ?v)))
    :effect (and (files-destroyed ?v) (not (discrepancy ?v))))
  (:action save-files
    :parameters (?v - archivist)
    :precondition (and (shredding-ordered ?v) (not (files-destroyed ?v)) (not (files-saved ?v)))
    :effect (and (files-saved ?v) (discrepancy ?v) (increase (attention ?v) 1)))

  ;; --- the dissident ----------------------------------------------------------------------
  ; if his own press has been raided, he prints on another cell's
  (:action print-leaflets
    :parameters (?j - dissident)
    :precondition (and (not (leaflets-printed ?j)) (not (arrested ?j)) (not (recanted ?j))
                       (<= (attention ?j) 3))
    :effect (and (leaflets-printed ?j) (increase (attention ?j) 1)))
  (:action distribute
    :parameters (?j - dissident ?l - place)
    :precondition (and (leaflets-printed ?j) (not (leaflets-out ?l)) (not (arrested ?j))
                       (not (recanted ?j)) (<= (attention ?j) 3))
    :effect (and (leaflets-out ?l) (increase (unrest ?l) 1) (increase (attention ?j) 1)))
  ; the sheet he quotes can only have come from one desk
  (:action expose-informer
    :parameters (?j - dissident ?k - informer ?v - archivist ?l - place)
    :precondition (and (or (has-file ?j) (files-saved ?v)) (not (informer-exposed ?k))
                       (not (arrested ?j)) (not (recanted ?j)) (<= (attention ?j) 3))
    :effect (and (informer-exposed ?k) (increase (unrest ?l) 1) (increase (attention ?j) 1)
                 (increase (attention ?v) 1)))
  (:action recant
    :parameters (?j - dissident)
    :precondition (and (under-observation ?j) (not (arrested ?j)) (not (turned ?j))
                       (not (recanted ?j)))
    :effect (and (recanted ?j) (not (under-observation ?j))))
  (:action sign-commitment
    :parameters (?j - dissident ?r - officer)
    :precondition (and (interrogated ?j) (arrested ?j) (not (refused ?j))
                       (not (turned ?j)))
    :effect (and (turned ?j) (not (arrested ?j))))
  (:action refuse-to-sign
    :parameters (?j - dissident ?r - officer)
    :precondition (and (interrogated ?j) (arrested ?j) (not (refused ?j))
                       (not (turned ?j)))
    :effect (and (refused ?j) (increase (attention ?j) 1)))
  (:action inform-on-archivist
    :parameters (?j - dissident ?v - archivist)
    :precondition (and (turned ?j) (has-file ?j) (not (under-observation ?v)))
    :effect (and (under-observation ?v) (released ?j)))

  ;; --- the informer -----------------------------------------------------------------------
  ; he needs conviction or a debt, and something to report; a report clears the debt
  (:action inform
    :parameters (?k - informer ?j - dissident)
    :precondition (and (willing ?k) (leaflets-printed ?j)
                       (not (informer-exposed ?k)) (not (under-observation ?j))
                       (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (under-observation ?j) (when (not (loyal ?k)) (not (willing ?k)))
                 (increase (attention ?j) 1)))
  (:action report-neighbour
    :parameters (?k - informer ?v - archivist ?p - person)
    :precondition (and (willing ?k) (warned ?p) (not (informer-exposed ?k))
                       (not (under-observation ?v)))
    :effect (and (under-observation ?v) (when (not (loyal ?k)) (not (willing ?k)))))
  (:action confess
    :parameters (?k - informer ?j - dissident ?l - place)
    :precondition (and (wavering ?l) (not (informer-exposed ?k)) (not (arrested ?j)))
    :effect (and (confessed ?k) (informer-exposed ?k)))

  ;; --- the neighbour ----------------------------------------------------------------------
  ; whoever asks for the grey card is watched from that day
  (:action apply-for-exit
    :parameters (?p - person ?r - officer ?l - place)
    :precondition (and (not (exit-applied ?p)) (not (crossed ?p)) (not (border-open ?l)))
    :effect (and (exit-applied ?p) (under-observation ?p)))
  ; the card at once, for a statement about the cellar
  (:action trade-statement
    :parameters (?p - person ?r - officer ?j - dissident ?l - place)
    :precondition (and (exit-applied ?p) (not (exit-granted ?p)) (leaflets-printed ?j)
                       (not (under-observation ?j)) (not (arrested ?j)) (not (recanted ?j))
                       (not (border-open ?l)))
    :effect (and (exit-granted ?p) (under-observation ?j)))
  (:action cross-border
    :parameters (?p - person ?l - place)
    :precondition (and (or (exit-granted ?p) (border-open ?l)) (not (crossed ?p)))
    :effect (and (crossed ?p) (not (under-observation ?p))))

  ;; --- the pastor -------------------------------------------------------------------------
  ; the police do not enter the church; the bishop hears about it instead, and restrains him:
  ; he can give the church to one man or to the street, not to both
  (:action shelter
    :parameters (?c - pastor ?j - dissident)
    :precondition (and (under-observation ?j) (not (sheltered ?j)) (not (arrested ?j))
                       (not (church-pressed ?c)))
    :effect (and (sheltered ?j) (church-pressed ?c)))
  ; prayers for the arrested, then candles in the street, once there is enough to pray about
  (:action hold-vigil
    :parameters (?c - pastor ?l - place)
    :precondition (and (>= (unrest ?l) 3) (not (church-pressed ?c)) (not (vigil-held ?l)))
    :effect (and (vigil-held ?l) (church-pressed ?c) (increase (unrest ?l) 1)))

  ;; --- the state officer ------------------------------------------------------------------
  (:action raid
    :parameters (?r - officer ?j - dissident ?l - place)
    :precondition (and (under-observation ?j) (>= (attention ?j) 2) (leaflets-printed ?j)
                       (not (sheltered ?j)) (not (press-raided ?j)) (not (recanted ?j)))
    :effect (and (press-raided ?j) (not (leaflets-printed ?j)) (arrested ?j)
                 (increase (unrest ?l) 1)))
  (:action query-ledger
    :parameters (?r - officer ?v - archivist)
    :precondition (and (discrepancy ?v) (not (under-observation ?v)))
    :effect (under-observation ?v))
  ; ends with a commitment to inform on the table
  (:action interrogate
    :parameters (?r - officer ?j - dissident)
    :precondition (and (arrested ?j) (not (interrogated ?j)))
    :effect (interrogated ?j))
  ; the strikers' first demand is the prisoner
  (:action release-prisoner
    :parameters (?r - officer ?j - dissident ?l - place)
    :precondition (and (arrested ?j) (strike-on ?l))
    :effect (and (not (arrested ?j)) (released ?j) (not (strike-on ?l))
                 (decrease (unrest ?l) 1)))
  ; a wavering state lets its malcontents go
  (:action grant-exit
    :parameters (?r - officer ?p - person ?l - place)
    :precondition (and (exit-applied ?p) (not (exit-granted ?p)) (not (crossed ?p))
                       (wavering ?l) (not (border-open ?l)))
    :effect (and (exit-granted ?p) (decrease (unrest ?l) 1)))
  (:action order-shredding
    :parameters (?r - officer ?v - archivist ?l - place)
    :precondition (and (wavering ?l) (not (shredding-ordered ?v)))
    :effect (shredding-ordered ?v))
  ; he puts it in writing only in panic, or from spite
  (:action order-fire
    :parameters (?r - officer ?h - commander ?l - place)
    :precondition (and (orders-requested ?l) (crowd-at ?l) (or (panicking ?l) (vindictive ?r))
                       (not (fire-ordered ?l)) (not (stood-down ?l)) (not (border-open ?l)))
    :effect (fire-ordered ?l))

  ;; --- the commander at the gate ----------------------------------------------------------
  (:action request-orders
    :parameters (?h - commander ?r - officer ?l - place)
    :precondition (and (crowd-at ?l) (not (orders-requested ?l)) (not (border-open ?l)))
    :effect (orders-requested ?l))
  (:action pass-order
    :parameters (?h - commander ?t - conscript ?l - place)
    :precondition (and (fire-ordered ?l) (crowd-at ?l) (not (ordered-fire ?t))
                       (not (stood-down ?l)) (not (border-open ?l)))
    :effect (ordered-fire ?t))
  ; he has asked, and he has a reason: the wireless says people may go, or his men will not
  (:action open-gate
    :parameters (?h - commander ?l - place)
    :precondition (and (crowd-at ?l) (orders-requested ?l)
                       (or (travel-announced ?l) (stood-down ?l)) (not (border-open ?l)))
    :effect (and (border-open ?l) (disobeyed ?h)))

  ;; --- the conscript ----------------------------------------------------------------------
  (:action obey-order
    :parameters (?t - conscript ?h - commander ?l - place)
    :precondition (and (ordered-fire ?t) (crowd-at ?l) (not (fired-on-crowd ?l))
                       (not (stood-down ?l))
                       (not (border-open ?l)))
    :effect (and (fired-on-crowd ?l) (unit-safe ?t) (not (crowd-at ?l))
                 (increase (unrest ?l) 1)))
  ; he is not alone: his unit wavers, or the leaflet or the candles have reached it
  (:action stand-down
    :parameters (?t - conscript ?l - place)
    :precondition (and (crowd-at ?l) (wavering ?l)
                       (or (garrison-wavers ?l) (leaflets-out ?l) (vigil-held ?l))
                       (not (stood-down ?l)) (not (fired-on-crowd ?l)) (not (border-open ?l)))
    :effect (and (stood-down ?l) (disobeyed ?t)))
  ; no grey card, but her name is not on the gate list either
  (:action let-through
    :parameters (?t - conscript ?p - person ?l - place)
    :precondition (and (warned ?p) (not (exit-granted ?p)) (not (under-observation ?p))
                       (not (crossed ?p)) (not (border-open ?l)))
    :effect (and (crossed ?p) (log-short ?t)))

  ;; --- the world's own moves (the happenings of paper_walls.py) ---------------------------
  (:action crowd-gathers
    :parameters (?l - place)
    :precondition (and (or (>= (unrest ?l) 3) (travel-announced ?l)) (not (crowd-at ?l))
                       (not (border-open ?l)))
    :effect (and (crowd-at ?l) (increase (unrest ?l) 1)))
  (:action strike-breaks-out
    :parameters (?l - place)
    :precondition (and (>= (unrest ?l) 4) (not (strike-on ?l)))
    :effect (strike-on ?l))
  (:action regime-wavers
    :parameters (?l - place)
    :precondition (and (or (crowd-at ?l) (strike-on ?l) (fired-on-crowd ?l))
                       (not (wavering ?l)))
    :effect (wavering ?l))
  (:action regime-panics
    :parameters (?l - place)
    :precondition (and (wavering ?l) (crowd-at ?l) (not (panicking ?l)) (not (border-open ?l)))
    :effect (panicking ?l))
  ; a spokesman reads out a travel rule nobody has briefed him on
  (:action travel-announcement
    :parameters (?l - place)
    :precondition (and (wavering ?l) (not (travel-announced ?l)) (not (border-open ?l)))
    :effect (travel-announced ?l)))
