;; Paper Walls, act one: plan weeks 40 and 41 in the last weeks of a police state.
;;
;; One smuggling route binds four desks. A courier brings a widow's asthma medicine and a
;; dissident's paper through a conscript's gate; the archivist upstairs holds the informer's
;; report about it, and her daughter's university place waits on a clean household file.
;; This file says what CAN happen; the module beside it names the happenings, and the
;; instances say where the act opens and what each person wants.
;;
;; Numbers: (attention ?x), how often a resident has been noted: at 2 the Section opens a
;; file on them. (breath ?m), the widow's lungs: 3 is well, 0 is the hospital.
;;
;; For polyscene's asp backend: at most four parameters an action (a wider one is never told),
;; and a number somebody has a preference on is raised or lowered, never assigned.
(define (domain paper-walls-act1)
  (:requirements :strips :typing :numeric-fluents :conditional-effects
                 :negative-preconditions :disjunctive-preconditions)
  (:types agent person place - object
          crossing town - place
          resident conscript bunkmate officer informer - agent
          archivist dissident widow daughter colleague - resident)
  (:predicates
    ;; the desk: report 4471, the ledger, the household file
    (report-received ?v - archivist) (ledger-due ?v - archivist) (knows-parcel ?v - archivist)
    (filed ?p - widow) (burned ?p - widow) (doctored ?v - archivist) (discrepancy ?v - archivist)
    (ledger-reconciled ?v - archivist) (carbon-missing ?v - archivist)
    (household-complete ?v - archivist) (household-flagged ?v - archivist)
    (took-blame ?v - archivist) (knows-ilona-circle ?v - archivist) (source-traced ?v - archivist)
    ;; the next desk
    (knows-gap ?b - colleague) (implicated ?b - colleague) (signed ?b - colleague)
    (reported ?b - colleague) (cleared ?b - colleague)
    ;; the cellar
    (courier-sheltered ?j - dissident) (has-paper ?j - dissident) (has-file ?j - dissident)
    (leaflets-printed ?j - dissident) (leaflets-distributed ?j - dissident)
    (asked-carbon ?j - dissident) (press-hidden ?j - dissident)
    (press-raided ?j - dissident) (arrested ?j - dissident) (questioned ?j - dissident)
    (silent ?j - dissident) (gave-name ?j - dissident) (recanted ?j - dissident)
    ;; the daughter: the circle, the review, the Section's approach
    (in-circle ?i - daughter) (at-risk ?i - daughter) (cut ?i - daughter) (renounced ?i - daughter)
    (approached ?i - daughter) (approach-blown ?i - daughter) (pledged ?i - daughter)
    (delivered ?i - daughter)
    (review-pending ?i - daughter) (review-called ?i - daughter) (review-deferred ?i - daughter)
    (review-refused ?i - daughter) (review-sat ?i - daughter) (admitted ?i - daughter)
    ;; the widow
    (has-medicine ?m - widow) (clinic-seen ?m - widow) (warned ?m - widow) (route-paused ?m - widow)
    (son-safe ?m - widow) (pleaded ?m - widow) (hospitalised ?m - widow)
    ;; the informer
    (rewarded ?k - informer) (exposed ?k - informer) (knows-ilona ?k - informer)
    ;; the gate
    (courier-at-gate ?l - crossing) (courier-through ?l - crossing) (courier-detained ?l - crossing)
    (courier-turned-back ?l - crossing) (courier-listed ?l - crossing) (border-report ?l - crossing)
    (route-burned ?l - crossing) (border-tightened ?l - crossing)
    (family-at-gate ?l - crossing) (family-through ?l - crossing) (family-detained ?l - crossing)
    (log-gap ?l - crossing) (log-covered ?l - crossing) (inquiry ?l - crossing)
    (unit-commended ?l - crossing) (on-report ?t - conscript) (confessed ?t - conscript)
    ;; everyone
    (liable ?x - agent) (under-observation ?x - resident) (paranoid ?c - town))
  (:functions (attention ?x - resident) (breath ?m - widow))

  ;; ===== Vera, the archivist (9) =======================================================
  (:action read-file
    :parameters (?v - archivist ?p - widow)
    :precondition (and (report-received ?v) (ledger-due ?v) (not (knows-parcel ?v)) (not (filed ?p)) (not (burned ?p)))
    :effect (knows-parcel ?v))
  (:action file-report
    :parameters (?v - archivist ?p - widow ?k - informer)
    :precondition (and (report-received ?v) (ledger-due ?v) (not (filed ?p)) (not (burned ?p)) (not (doctored ?v)))
    :effect (and (filed ?p) (under-observation ?p) (household-complete ?v) (rewarded ?k)
                 (ledger-reconciled ?v)))
  ;; the gap she leaves has the intake clerk's initials beside it
  (:action burn-report
    :parameters (?v - archivist ?p - widow ?b - colleague)
    :precondition (and (report-received ?v) (ledger-due ?v) (not (filed ?p)) (not (burned ?p)) (not (doctored ?v)))
    :effect (and (burned ?p) (discrepancy ?v) (implicated ?b) (knows-gap ?b)))
  ;; retyped from the carbon, so it needs one
  (:action recover-report
    :parameters (?v - archivist ?p - widow ?k - informer ?b - colleague)
    :precondition (and (burned ?p) (discrepancy ?v) (not (carbon-missing ?v)) (or (under-observation ?v) (reported ?b)))
    :effect (and (filed ?p) (not (burned ?p)) (not (discrepancy ?v)) (not (implicated ?b))
                 (under-observation ?p) (household-complete ?v) (rewarded ?k) (ledger-reconciled ?v)))
  (:action doctor-ledger
    :parameters (?v - archivist ?b - colleague)
    :precondition (and (discrepancy ?v) (not (under-observation ?v)) (not (doctored ?v)))
    :effect (and (doctored ?v) (not (discrepancy ?v)) (ledger-reconciled ?v) (implicated ?b)
                 (household-complete ?v)))
  (:action warn
    :parameters (?v - archivist ?p - widow)
    :precondition (and (knows-parcel ?v) (not (warned ?p)) (not (hospitalised ?p)))
    :effect (and (warned ?p) (household-flagged ?v) (increase (attention ?v) 1)))
  ;; the carbon stays in the intake binder, whatever became of the report
  (:action leak-file
    :parameters (?v - archivist ?j - dissident ?b - colleague)
    :precondition (and (report-received ?v) (ledger-due ?v) (not (has-file ?j)) (not (carbon-missing ?v)) (not (arrested ?j))
                       (not (recanted ?j)))
    :effect (and (has-file ?j) (carbon-missing ?v) (knows-gap ?b) (increase (attention ?v) 1)))
  (:action take-blame
    :parameters (?v - archivist ?b - colleague)
    :precondition (and (implicated ?b) (not (took-blame ?v)) (or (under-observation ?v) (reported ?b)))
    :effect (and (took-blame ?v) (not (implicated ?b)) (under-observation ?v) (household-flagged ?v)))
  (:action report-jan
    :parameters (?v - archivist ?j - dissident)
    :precondition (and (knows-ilona-circle ?v) (not (under-observation ?j)) (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (under-observation ?j) (household-complete ?v)))

  ;; ===== Jan, the dissident (12) =======================================================
  (:action receive-courier
    :parameters (?j - dissident ?m - widow ?l - crossing)
    :precondition (and (courier-through ?l) (not (courier-sheltered ?j)) (not (arrested ?j)))
    :effect (and (courier-sheltered ?j) (has-paper ?j) (has-medicine ?m) (increase (attention ?j) 1)
                 (when (<= (breath ?m) 2) (increase (breath ?m) 1))
                 (when (<= (breath ?m) 1) (increase (breath ?m) 1))
                 (when (<= (breath ?m) 0) (increase (breath ?m) 1))))
  (:action print-leaflets
    :parameters (?j - dissident ?i - daughter)
    :precondition (and (has-paper ?j) (not (press-hidden ?j)) (not (press-raided ?j)) (not (leaflets-printed ?j))
                       (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (leaflets-printed ?j) (when (in-circle ?i) (at-risk ?i))))
  (:action distribute
    :parameters (?j - dissident ?i - daughter ?l - crossing)
    :precondition (and (leaflets-printed ?j) (not (leaflets-distributed ?j)) (not (press-raided ?j)) (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (leaflets-distributed ?j) (border-tightened ?l) (increase (attention ?j) 1)
                 (when (in-circle ?i) (and (at-risk ?i) (increase (attention ?i) 1)))))
  (:action expose-informer
    :parameters (?j - dissident ?k - informer ?v - archivist)
    :precondition (and (has-file ?j) (not (exposed ?k)) (not (press-hidden ?j)) (not (press-raided ?j))
                       (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (exposed ?k) (source-traced ?v)))
  (:action ask-carbon
    :parameters (?j - dissident ?i - daughter)
    :precondition (and (in-circle ?i) (not (has-file ?j)) (not (asked-carbon ?j)) (not (arrested ?j))
                       (not (recanted ?j)) (not (gave-name ?j)))
    :effect (and (asked-carbon ?j) (at-risk ?i)))
  (:action cut-ilona
    :parameters (?j - dissident ?i - daughter)
    :precondition (and (in-circle ?i) (at-risk ?i) (not (arrested ?j)) (not (cut ?i)))
    :effect (and (not (in-circle ?i)) (not (at-risk ?i)) (cut ?i)))
  ;; the press goes to a barn in pieces: nothing to seize, nothing to print on
  (:action hide-press
    :parameters (?j - dissident ?c - town)
    :precondition (and (or (under-observation ?j) (paranoid ?c)) (not (press-hidden ?j)) (not (press-raided ?j))
                       (not (arrested ?j)) (not (recanted ?j)))
    :effect (press-hidden ?j))
  ;; a signed statement ends the case, in the street or in the cell
  (:action recant
    :parameters (?j - dissident ?i - daughter)
    :precondition (and (or (under-observation ?j) (arrested ?j)) (not (recanted ?j)))
    :effect (and (recanted ?j) (not (under-observation ?j)) (not (arrested ?j)) (not (silent ?j))
                 (assign (attention ?j) 0) (not (at-risk ?i))))
  ;; with no evidence seized, the hold runs out and he goes home
  (:action stay-silent
    :parameters (?j - dissident ?r - officer)
    :precondition (and (arrested ?j) (not (silent ?j)))
    :effect (and (silent ?j) (when (not (press-raided ?j)) (not (arrested ?j)))))
  (:action give-courier
    :parameters (?j - dissident ?r - officer ?l - crossing)
    :precondition (and (arrested ?j) (not (gave-name ?j)) (courier-sheltered ?j) (not (route-burned ?l)))
    :effect (and (gave-name ?j) (not (silent ?j)) (not (arrested ?j)) (route-burned ?l)))
  (:action give-ilona
    :parameters (?j - dissident ?r - officer ?i - daughter)
    :precondition (and (arrested ?j) (not (gave-name ?j)) (or (in-circle ?i) (cut ?i)) (not (under-observation ?i)))
    :effect (and (gave-name ?j) (not (silent ?j)) (not (arrested ?j)) (under-observation ?i)))
  (:action give-vera
    :parameters (?j - dissident ?r - officer ?v - archivist)
    :precondition (and (arrested ?j) (not (gave-name ?j)) (has-file ?j) (not (under-observation ?v)))
    :effect (and (gave-name ?j) (not (silent ?j)) (not (arrested ?j)) (under-observation ?v)))

  ;; ===== Tomas, the conscript at the gate (7) ==========================================
  ;; the line missing from the log is his bunkmate's; a man on the list is asked after
  (:action let-pass-courier
    :parameters (?t - conscript ?o - bunkmate ?l - crossing)
    :precondition (and (courier-at-gate ?l) (not (courier-through ?l)) (not (courier-detained ?l)))
    :effect (and (courier-through ?l) (not (courier-at-gate ?l)) (log-gap ?l) (liable ?o) (when (courier-listed ?l) (inquiry ?l))))
  (:action detain-courier
    :parameters (?t - conscript ?m - widow ?l - crossing)
    :precondition (and (courier-at-gate ?l) (not (courier-through ?l)) (not (courier-detained ?l)))
    :effect (and (courier-detained ?l) (not (courier-at-gate ?l)) (border-report ?l) (unit-commended ?l)
                 (increase (attention ?m) 1)))
  ;; refused entry: no line in the log, no arrest, no parcel; he may try another night
  (:action turn-back-courier
    :parameters (?t - conscript ?l - crossing)
    :precondition (and (courier-at-gate ?l) (not (courier-listed ?l)) (not (courier-through ?l))
                       (not (courier-detained ?l)) (not (courier-turned-back ?l)))
    :effect (and (courier-turned-back ?l) (not (courier-at-gate ?l))))
  (:action let-pass-family
    :parameters (?t - conscript ?o - bunkmate ?l - crossing)
    :precondition (and (family-at-gate ?l) (not (family-through ?l)) (not (family-detained ?l)))
    :effect (and (family-through ?l) (not (family-at-gate ?l)) (log-gap ?l) (liable ?o) (when (border-tightened ?l) (inquiry ?l))))
  (:action detain-family
    :parameters (?t - conscript ?l - crossing)
    :precondition (and (family-at-gate ?l) (not (family-through ?l)) (not (family-detained ?l)))
    :effect (and (family-detained ?l) (not (family-at-gate ?l)) (unit-commended ?l)))
  (:action confess-gap
    :parameters (?t - conscript ?o - bunkmate ?l - crossing)
    :precondition (and (log-gap ?l) (inquiry ?l) (liable ?o) (not (confessed ?t)))
    :effect (and (confessed ?t) (on-report ?t) (not (liable ?o)) (not (log-gap ?l))))
  (:action name-route
    :parameters (?t - conscript ?o - bunkmate ?m - widow ?l - crossing)
    :precondition (and (inquiry ?l) (courier-through ?l) (or (log-gap ?l) (on-report ?t)) (not (confessed ?t))
                       (not (route-burned ?l)))
    :effect (and (route-burned ?l) (not (log-gap ?l)) (not (liable ?o)) (not (on-report ?t))
                 (increase (attention ?m) 1)))

  ;; ===== Ondra, who keeps the log (2) ==================================================
  (:action cover-log
    :parameters (?o - bunkmate ?l - crossing)
    :precondition (and (log-gap ?l) (not (inquiry ?l)) (not (log-covered ?l)))
    :effect (and (log-covered ?l) (not (log-gap ?l)) (liable ?o)))
  (:action report-tomas
    :parameters (?o - bunkmate ?t - conscript ?l - crossing)
    :precondition (and (or (log-gap ?l) (log-covered ?l)) (inquiry ?l) (liable ?o) (not (on-report ?t)))
    :effect (and (on-report ?t) (not (liable ?o))))

  ;; ===== Ilona, the daughter (6) =======================================================
  (:action join-circle
    :parameters (?i - daughter ?j - dissident)
    :precondition (and (not (in-circle ?i)) (not (renounced ?i)) (not (cut ?i)) (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (in-circle ?i) (at-risk ?i)))
  (:action take-carbon
    :parameters (?i - daughter ?j - dissident ?v - archivist ?b - colleague)
    :precondition (and (in-circle ?i) (asked-carbon ?j) (not (has-file ?j)) (not (carbon-missing ?v))
                       (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (has-file ?j) (carbon-missing ?v) (knows-gap ?b)))
  ;; the public statement: she names the cellar, and the committee sits again;
  ;; an approach left open is moot, since only who has not renounced can answer it
  (:action renounce
    :parameters (?i - daughter ?j - dissident)
    :precondition (and (in-circle ?i) (or (review-deferred ?i) (under-observation ?i)) (not (renounced ?i)))
    :effect (and (renounced ?i) (not (in-circle ?i)) (not (at-risk ?i))
                 (when (not (recanted ?j)) (under-observation ?j)) (not (under-observation ?i)) (assign (attention ?i) 0)
                 (review-pending ?i) (not (review-deferred ?i)) (not (review-refused ?i)) (not (review-sat ?i))))
  ;; the private one: she keeps her seat in the cellar and signs to report from it
  (:action sign-pledge
    :parameters (?i - daughter ?r - officer)
    :precondition (and (approached ?i) (in-circle ?i) (not (pledged ?i)))
    :effect (and (pledged ?i) (not (approached ?i)) (not (under-observation ?i)) (assign (attention ?i) 0)
                 (review-pending ?i) (not (review-deferred ?i)) (not (review-refused ?i)) (not (review-sat ?i))))
  (:action report-circle
    :parameters (?i - daughter ?j - dissident)
    :precondition (and (pledged ?i) (in-circle ?i) (not (delivered ?i)) (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (delivered ?i) (under-observation ?j)))
  ;; a recruit who talks about the approach is of no use to the Section
  (:action tell-mother
    :parameters (?i - daughter ?v - archivist)
    :precondition (and (approached ?i) (not (renounced ?i)))
    :effect (and (not (approached ?i)) (approach-blown ?i) (knows-ilona-circle ?v)))

  ;; ===== Marta, the widow (4) ==========================================================
  (:action send-word
    :parameters (?m - widow ?l - crossing)
    :precondition (and (warned ?m) (not (route-paused ?m)) (not (hospitalised ?m)) (not (courier-at-gate ?l)) (not (route-burned ?l)))
    :effect (and (route-paused ?m) (son-safe ?m)))
  ;; the state's own inhaler: weaker, and the card index asks what she took before
  (:action visit-clinic
    :parameters (?m - widow)
    :precondition (and (<= (breath ?m) 2) (not (has-medicine ?m)) (not (clinic-seen ?m)) (not (hospitalised ?m)))
    :effect (and (clinic-seen ?m) (increase (breath ?m) 1) (increase (attention ?m) 1)))
  (:action plead-kastan
    :parameters (?m - widow ?k - informer ?i - daughter)
    :precondition (and (in-circle ?i) (<= (breath ?m) 1) (not (has-medicine ?m)) (not (hospitalised ?m))
                       (not (pleaded ?m)) (not (exposed ?k)))
    :effect (and (pleaded ?m) (knows-ilona ?k) (not (route-paused ?m)) (not (son-safe ?m))
                 (when (>= (attention ?m) 1) (decrease (attention ?m) 1))))
  (:action go-to-hospital
    :parameters (?m - widow ?v - archivist)
    :precondition (and (<= (breath ?m) 0) (not (hospitalised ?m)))
    :effect (and (hospitalised ?m) (increase (breath ?m) 2) (under-observation ?m) (increase (attention ?v) 1)))

  ;; ===== Berta, at the next desk (2) ===================================================
  (:action report-colleague
    :parameters (?b - colleague ?v - archivist)
    :precondition (and (knows-gap ?b) (or (implicated ?b) (signed ?b)) (not (reported ?b)) (not (liable ?b))
                       (not (under-observation ?v)))
    :effect (and (reported ?b) (cleared ?b) (not (implicated ?b)) (discrepancy ?v) (not (ledger-reconciled ?v))
                 (under-observation ?v)))
  (:action cover-vera
    :parameters (?b - colleague ?v - archivist)
    :precondition (and (knows-gap ?b) (implicated ?b) (discrepancy ?v) (not (under-observation ?v)) (not (liable ?b)))
    :effect (and (liable ?b) (ledger-reconciled ?v) (not (discrepancy ?v)) (not (carbon-missing ?v))))

  ;; ===== Kastan, caretaker and informer (3) =================================
  ;; he reports to the Section while it pays him; what he tells Vera is his own errand
  (:action inform
    :parameters (?k - informer ?j - dissident ?i - daughter)
    :precondition (and (rewarded ?k) (or (courier-sheltered ?j) (leaflets-printed ?j)) (not (exposed ?k))
                       (not (under-observation ?j)) (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (under-observation ?j) (when (knows-ilona ?k) (increase (attention ?i) 2))))
  (:action report-neighbour
    :parameters (?k - informer ?v - archivist)
    :precondition (and (rewarded ?k) (household-flagged ?v) (not (exposed ?k)) (not (under-observation ?v)))
    :effect (under-observation ?v))
  (:action tell-archivist
    :parameters (?k - informer ?v - archivist)
    :precondition (and (knows-ilona ?k) (not (knows-ilona-circle ?v)) (not (exposed ?k)))
    :effect (knows-ilona-circle ?v))

  ;; ===== Captain Rybar, the Section (15) ===============================================
  (:action meet-informer
    :parameters (?r - officer ?k - informer)
    :precondition (and (not (rewarded ?k)) (not (exposed ?k)))
    :effect (rewarded ?k))
  (:action press-colleague
    :parameters (?r - officer ?b - colleague ?v - archivist)
    :precondition (and (ledger-due ?v) (not (signed ?b)) (not (reported ?b)))
    :effect (signed ?b))
  (:action open-dossier
    :parameters (?r - officer ?x - resident)
    :precondition (and (>= (attention ?x) 2) (not (under-observation ?x)))
    :effect (under-observation ?x))
  (:action query-ledger
    :parameters (?r - officer ?v - archivist)
    :precondition (and (not (under-observation ?v)) (or (discrepancy ?v) (source-traced ?v)))
    :effect (under-observation ?v))
  ;; a parcel was seized, and the ledger shows no word of the report on it
  (:action check-seizure
    :parameters (?r - officer ?v - archivist ?l - crossing)
    :precondition (and (border-report ?l) (not (ledger-reconciled ?v)) (not (under-observation ?v)))
    :effect (under-observation ?v))
  ;; the widow's post is opened, and the son's letters give the courier's nights
  (:action intercept-mail
    :parameters (?r - officer ?m - widow ?l - crossing)
    :precondition (and (under-observation ?m) (not (route-paused ?m)) (not (route-burned ?l)) (not (courier-listed ?l)))
    :effect (courier-listed ?l))
  (:action list-route
    :parameters (?r - officer ?p - widow ?l - crossing)
    :precondition (and (or (filed ?p) (border-report ?l)) (not (courier-listed ?l)))
    :effect (courier-listed ?l))
  (:action detain-for-questioning
    :parameters (?r - officer ?j - dissident)
    :precondition (and (under-observation ?j) (not (questioned ?j)) (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (questioned ?j) (arrested ?j)))
  (:action raid
    :parameters (?r - officer ?j - dissident ?i - daughter ?c - town)
    :precondition (and (under-observation ?j) (or (leaflets-printed ?j) (paranoid ?c)) (not (press-hidden ?j))
                       (not (press-raided ?j)) (not (arrested ?j)) (not (recanted ?j)))
    :effect (and (press-raided ?j) (arrested ?j) (not (has-paper ?j)) (when (in-circle ?i) (under-observation ?i))))
  (:action hold-review
    :parameters (?r - officer ?i - daughter ?v - archivist)
    :precondition (and (review-pending ?i) (not (review-deferred ?i)) (not (renounced ?i)) (not (pledged ?i))
                       (or (household-flagged ?v) (discrepancy ?v) (under-observation ?i) (approach-blown ?i)))
    :effect (review-deferred ?i))
  (:action offer-place
    :parameters (?r - officer ?i - daughter)
    :precondition (and (in-circle ?i) (or (review-deferred ?i) (under-observation ?i))
                       (not (approached ?i)) (not (approach-blown ?i)) (not (pledged ?i)))
    :effect (approached ?i))
  (:action review-admits
    :parameters (?r - officer ?i - daughter ?v - archivist)
    :precondition (and (review-called ?i) (review-pending ?i) (not (review-deferred ?i)) (not (under-observation ?i))
                       (or (renounced ?i) (delivered ?i) (and (household-complete ?v) (not (household-flagged ?v)))))
    :effect (and (admitted ?i) (review-sat ?i) (not (review-pending ?i))))
  (:action review-defers
    :parameters (?r - officer ?i - daughter ?v - archivist)
    :precondition (and (review-called ?i) (review-pending ?i) (not (under-observation ?i))
                       (not (renounced ?i)) (not (delivered ?i))
                       (or (not (household-complete ?v)) (household-flagged ?v) (review-deferred ?i)))
    :effect (and (review-deferred ?i) (not (admitted ?i)) (review-sat ?i) (not (review-pending ?i))))
  (:action review-refuses
    :parameters (?r - officer ?i - daughter)
    :precondition (and (review-called ?i) (review-pending ?i) (under-observation ?i))
    :effect (and (review-refused ?i) (not (admitted ?i)) (review-sat ?i) (not (review-pending ?i))))

  ;; ===== happenings: nobody's move =====================================================
  (:action ledger-called
    :parameters (?v - archivist)
    :precondition (not (ledger-due ?v))
    :effect (ledger-due ?v))
  (:action medicine-runs-down
    :parameters (?m - widow)
    :precondition (and (not (has-medicine ?m)) (not (hospitalised ?m)) (>= (breath ?m) 1))
    :effect (decrease (breath ?m) 1))
  (:action review-convened
    :parameters (?i - daughter)
    :precondition (and (review-pending ?i) (not (review-called ?i)))
    :effect (review-called ?i))
  (:action courier-arrives
    :parameters (?l - crossing ?m - widow)
    :precondition (and (not (courier-at-gate ?l)) (not (courier-through ?l)) (not (courier-detained ?l))
                       (not (route-paused ?m)) (not (route-burned ?l)))
    :effect (courier-at-gate ?l))
  (:action inquiry-at-post
    :parameters (?l - crossing)
    :precondition (and (not (inquiry ?l)) (or (log-gap ?l) (log-covered ?l) (courier-listed ?l)))
    :effect (inquiry ?l))
  ;; whoever has been noted once is now a suspect; Ilona would be a fifth parameter, and the
  ;; Section reaches her through the review
  (:action regime-paranoid
    :parameters (?c - town ?v - archivist ?j - dissident ?m - widow)
    :precondition (and (not (paranoid ?c))
                       (or (leaflets-distributed ?j) (discrepancy ?v) (source-traced ?v)))
    :effect (and (paranoid ?c)
                 (when (= (attention ?v) 1) (assign (attention ?v) 2))
                 (when (= (attention ?j) 1) (assign (attention ?j) 2))
                 (when (= (attention ?m) 1) (assign (attention ?m) 2))))
  (:action family-arrives
    :parameters (?l - crossing ?m - widow)
    :precondition (and (not (family-at-gate ?l)) (not (family-through ?l)) (not (family-detained ?l))
                       (or (border-tightened ?l) (route-paused ?m)))
    :effect (family-at-gate ?l)))
