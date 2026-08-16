;; cameo-toy v20: simplified geopolitical event domain loosely based on the
;; CAMEO event ontology (Conflict and Mediation Event Observations),
;; the coding scheme used for news-derived event data (e.g. GDELT/ICEWS).
;; Each action is tagged with the CAMEO top-level category it abstracts.
;;
;; Changes from v19: THE FULL TAXONOMY. Every CAMEO top-level root now
;; has at least one action: the four roots still uncovered (01 make
;; public statement, 02 appeal, 09 investigate, 20 use unconventional
;; mass violence) close with five actions and ONE new predicate —
;; (appealed ?s ?t), directed, starts false everywhere, so problem
;; files and the grounder parse unchanged (the demanded/initiated
;; precedent):
;;   - appeal-for-support ?s ?t ?adv (CAMEO 02) and answer-appeal
;;     ?s ?t (CAMEO 07): the plea and its payoff — the non-coercive
;;     mirror of demand/concede-demand. A power facing a
;;     hostile-or-worse adversary lays a public appeal before a third
;;     party on workable terms; the appeal goes ON RECORD and the
;;     answer is provide-aid's sibling freed of the neutral gate: aid
;;     to a TENSE friend was unreachable (provide-aid opens ties at
;;     neutral, sustain-ally needs a standing front), so the era's
;;     commonest patronage arc — the embattled power's appeal,
;;     answered in aid — was untellable. The answer mints the tie,
;;     moves the tribute and clears the appeal; while it stands, the
;;     appeal also drives any thaw on the dyad (the driver menu reads
;;     it), so the plea is a REASON in the story, not just a beat.
;;   - promise-reforms ?g ?p (CAMEO 01): the statement act with real
;;     mechanics — the empty-promise protest defusal: the street
;;     pauses on words alone and the grievance STAYS (concede's
;;     verbal sibling: no reform, no relief). Protest now has three
;;     answers — yield (concede), force (crackdown), words — and the
;;     promise-then-nothing scam arc tells itself: the discontent
;;     stands, so the protests can return.
;;   - open-investigation ?x ?s ?t (CAMEO 09): condemn-aggression's
;;     judicial sibling (the action-split idiom) — a neutral
;;     bystander opens a formal inquiry into a warring power's
;;     conduct and relations sour one rung. Gated on (initiated ?s
;;     ?t) POSITIVELY: investigations follow documented aggression —
;;     condemnation stays available for unrecorded wars, where
;;     pricing decides. Carries condemn-aggression's bystander
;;     guards (v16).
;;   - atrocity ?s ?t ?p (CAMEO 20): mass violence against the
;;     population, in open war or under occupation — no chest floor
;;     (collapsing forces commit them), a heavy toll on the target
;;     and nothing material on the perpetrator: the price is carried
;;     entirely by the envelope — root 20 prices at the record's
;;     rarity cap in any ordinary week, plus the taxonomy's top
;;     severity offset — so the beat is tellable only where the
;;     record actually reports such violence, and even there it
;;     crowds the story's whole rarity budget.
;; v19 remains frozen as the previous reference model.
;;
;; Changes from v18: PATRONAGE WITHOUT TREATY, PRESSURE BELOW
;; HOSTILITY, DECOUPLING ON PURPOSE. Three patterns that carry whole
;; eras of the record were still untellable — each is a sibling of a
;; standing action (the action-split idiom), discriminated by
;; precondition, and none needs a new predicate or constant, so
;; problem files and the grounder parse unchanged:
;;   - arm-partner ?s ?t ?adv (CAMEO 07): arm-ally's TREATY-FREE
;;     sibling — security assistance to a threatened trade partner
;;     that is not a treaty ally: the defining patronage pattern of
;;     the era (Washington arming Kyiv before 2022, or Taipei — no
;;     alliance in the curated table, no way to buy either a war
;;     footing under v18; sustain-ally only funds a front already
;;     standing). Same gates as arm-ally with the alliance license
;;     swapped for the partner tie: (not (allied ?s ?t)) keeps the
;;     split crisp, the workable-terms idiom keeps the dyad below
;;     hostility (partners survives hostility — the US-China shape —
;;     and arming a partner you are hostile with is no patronage),
;;     and the v18 friction guard carries over: no arming anyone
;;     against the patron's own treaty ally.
;;   - targeted-sanctions ?s ?t ?p (CAMEO 17): the imposing family's
;;     TENSE sibling — Magnitsky-style measures: sanctions news is
;;     everyday fare on merely-tense dyads, yet the whole imposing
;;     family gated on hostile, so the record's commonest root-17
;;     story could not be told below the threshold. Tense ONLY (at
;;     hostile the heavier family applies — the split stays crisp):
;;     the marker goes on the books and the target's street sours,
;;     but the trade tie is NOT severed and no economy moves —
;;     measures aimed at elites, not decoupling. Boolean-only
;;     effects, so the no-vacuous-steps check forbids re-imposition
;;     with no numeric loophole; the standing relief arcs
;;     (lift-sanctions, deescalate-relief after an escalation)
;;     already read the marker, so the package has its terminals.
;;   - cut-ties ?s ?t (CAMEO 16): cut-aid's PARTNERS sibling — the
;;     deliberate decoupling: a standing partnership wound down once
;;     the dyad sours, no sanctions regime needed. Severing was
;;     reachable only as a side effect of the imposing family or of
;;     war entry, so de-risking — the era's signature economic story
;;     — read as nothing at all. The coercion rung below sanctions on
;;     the economic track: the tie ends both ways, nothing else
;;     moves. Either partner may cut, whatever the gradient —
;;     diversifying away from a supplier is decoupling too.
;; v18 remains frozen as the previous reference model.
;;
;; Changes from v17: THE SHADOW WAR, FOLDING UNDER PRESSURE, LEAVING
;; CLEAN. A realism pass against v17 found two arcs the record tells
;; in ordinary weeks that the mechanics could not, one relief still
;; missing its street, and three doors standing open that the
;; alliance-friction and relief-first idioms had already closed
;; everywhere else. No new predicates and no new constants, so
;; problem files and the grounder parse unchanged:
;;   - covert-op ?s ?t ?p (CAMEO 18): the SHADOW WAR — skirmish's
;;     non-adjacent sibling (the action-split idiom): sabotage, cyber
;;     attacks and deniable strikes between hostile powers that share
;;     no border. skirmish gates on adjacency and strike OPENS a war
;;     (and needs strike reach) — so the years-long IRN-ISR shadow
;;     campaign, the very norm the June 2025 war broke FROM, was
;;     untellable: a non-adjacent hostile dyad had no move between
;;     words and war. Same sub-threshold doctrine as skirmish: no
;;     mobilization, no deterrence margin, no ladder move — the
;;     target pays a point, its public radicalizes, the incident can
;;     be answered. The envelope discriminates the siblings by root:
;;     a border clash reads as root 19, covert action as root 18 —
;;     priced by what the week's record actually shows.
;;   - concede-under-duress ?s ?t (CAMEO 08): concede-demand's
;;     HOSTILE sibling (the action-split idiom). v16 let claims be
;;     pressed on hostile dyads (press-demands) but the answering
;;     move, concede-demand, still gates on tense — so an ultimatum
;;     under hostility could only be folded to after a de-escalation,
;;     which needs the mediated talks the fold itself makes
;;     unnecessary. Same mechanics one rung up: UNILATERAL and
;;     MATERIAL — no talks (capitulation is unilateral,
;;     yield-to-pressure's precedent), the standing demand met and
;;     cleared, a point of economy changes hands, and the ladder
;;     settles ONE rung in the winner's favor (hostile -> tense; the
;;     tense -> neutral settling remains concede-demand's).
;;   - withdraw SPLITS (the deescalate/deescalate-relief pattern):
;;     v14 taught lift-sanctions and reward-reform that relief calms
;;     the street, v15 taught deescalate — but the occupation's own
;;     ending never learned it: withdraw deleted the occupation and
;;     left the discontent it had sown standing forever. withdraw now
;;     covers the calm-street case (one population group per country
;;     by convention, so (not (discontent ?p ?t)) states it) and
;;     withdraw-relief ?s ?t ?p the discontented one, clearing the
;;     grievance with its cause — the same approximation as every
;;     other relief: one relief clears it whatever mix of causes
;;     sowed it.
;;   - form-alliance gains (not (sanctions ?a ?b)) and (not
;;     (sanctions ?b ?a)): relief first, ties second (v16's rule for
;;     forge-ties and provide-aid). A package survives the dyad's
;;     cooling — the target-initiated path down leaves the imposer's
;;     sanctions standing at tense and below — so two countries could
;;     seal mutual defense straight through a standing sanctions
;;     wall. The third member of the tie-forming family now carries
;;     the family's guard.
;;   - arm-ally and sustain-ally gain (not (allied ?s ?adv)):
;;     alliance friction (v15's rule) — siding against a treaty ally
;;     passes through renounce-alliance first. Both actions guarded
;;     the client but never the FRONT: a patron allied to both sides
;;     could mass one ally's forces against the other, or bankroll a
;;     war on its own treaty partner, with both pacts standing.
;;     Priced before (cross-purposes); forbidden now — back-ally's
;;     precedent, the fourth road closed.
;; v17 remains frozen as the previous reference model.
;;
;; Changes from v16: STRIKE REACH. (major-power ?c) had two meanings
;; folded into one name: the great-power STANDING the encodings read
;; (shared-orbit geometry, restraint pricing) and the long-range
;; strike CAPABILITY the strike action gated on. The June 2025
;; Iran-Israel war is the counterexample on the record: two
;; non-adjacent regional powers striking each other, neither a great
;; power — inexpressible under v16, where a war beat needed a border
;; (attack) or P5 standing (strike). (strike-reach ?c) now carries
;; the capability meaning — strike gates on it, and the grounder
;; grants it to every major power plus the curated regional strike
;; forces — while major-power keeps the standing meaning the
;; encodings read. Starts false everywhere, so problem files and the
;; grounder parse unchanged (the initiated/fresh-alliance precedent).
;;
;; Changes from v15: DEMANDS ON RECORD, PATRONAGE DOWNHILL. Encoding
;; sessions against v15 found the plausibility layer repeatedly
;; re-deriving, at cost, facts the mechanics could simply state — the
;; solver kept walking through three doors pricing was guarding:
;;   - (demanded ?s ?t): the demand goes ON RECORD -- directed, set by
;;     demand, required and cleared by concede-demand (you concede to
;;     the party that demanded of you), dropped by negotiate (mutual
;;     settlement withdraws the claim; deleting an absent fluent is a
;;     no-op). v15 left concede-demand permissive ("pricing decides")
;;     and the solver bought peace from countries that had demanded
;;     nothing, week after week -- a concession is now a CONSEQUENCE,
;;     reachable only downstream of an in-story demand. Starts false
;;     everywhere, so problem files and the grounder parse unchanged
;;     (the initiated/fresh-alliance precedent).
;;   - sustain-ally gains arm-ally's economy gradient
;;     (> (economy ?s) (economy ?t)): patrons fund clients, never the
;;     reverse -- v15 stated the idiom for arming but not for funding,
;;     and a war-torn minnow could bankroll a superpower's front.
;;   - recover gains a capacity ceiling (<= (economy ?c) 9): national
;;     capacity saturates -- rebuilding is for the damaged, not a free
;;     pump above the grounded scale (10 is the scale's top).
;;   - press-demands ?s ?t (CAMEO 10): the ULTIMATUM UNDER TENSION --
;;     demand's sibling (the action-split idiom). Gating concede-demand
;;     on the record left it reachable only downstream of demand, and
;;     demand opens disputes (revisionist, from neutral) -- so the
;;     board's STANDING tense dyads could never tell a demand ->
;;     concession arc at all. press-demands lets any power lay a claim
;;     on a dyad already tense: boolean-only effect (demanded ?s ?t),
;;     so the no-vacuous-steps check forbids re-pressing a standing
;;     claim; the claim clears as before (met by concede-demand,
;;     dropped by negotiate).
;;   - back-ally gains (not (allied ?x ?s)): the alliance-friction
;;     pass (v15) covered threaten and condemn-aggression but missed
;;     the third road into hostility -- a country allied to BOTH
;;     belligerents could back one and turn hostile on the other with
;;     the alliance still standing, the exact allied-and-hostile state
;;     v15 closed. Siding against a treaty ally passes through
;;     renounce-alliance first, like every other crossing.
;; v15 remains frozen as the previous reference model.
;;
;; Changes from v14: WINNING BELOW WAR, LOSING WHAT YOU HOLD. A model
;; review of v14 found one reachable-state leak, one unfinished v14
;; fix, two untellable resolution futures and one untellable kind of
;; week. One new predicate -- (initiated ?s ?t), which starts false
;; everywhere, so problem files and the grounder parse unchanged --
;; and five new actions close them:
;;   - the WORKABLE-TERMS LEAK closes: threaten does not sever
;;     partners, so hostile + partners is reachable (deliberately: the
;;     US-China shape) -- but form-alliance and mediate/
;;     mediate-conflict read (partners ...) as "workable terms", so
;;     two mutually HOSTILE trade partners could ally (the
;;     allied-and-hostile sibling of the allied-and-at-war state v14
;;     killed), and a broker hostile with one belligerent could
;;     mediate its war. All three now also require the read dyad to
;;     sit below hostility on the ladder.
;;   - liberate ?s ?t (CAMEO 19): occupy's mirror -- the occupied
;;     drives the occupier out once the war is back on, its forces
;;     point at the occupier, and the occupier's war chest is empty.
;;     In v14 (occupies ...) was deleted only by withdraw, gated on
;;     peace: the occupier left by its own grace or not at all, so the
;;     contested resolution future -- reconquest -- was untellable.
;;   - exploit-occupation ?s ?t ?p (CAMEO 17): holding ground stops
;;     being free -- the occupier squeezes the held economy, a point a
;;     beat, taken rather than burned, and the squeeze radicalizes the
;;     occupied public. Seize -> exploit -> (liberate | withdraw) is
;;     now a full arc with stakes at every step.
;;   - deescalate SPLITS (the action-split idiom): plain deescalate
;;     now covers dyads with no standing package; deescalate-relief
;;     covers the yielder-with-sanctions case and clears the target's
;;     discontent along with the package. v14 taught lift-sanctions
;;     and reward-reform that relief calms the street -- but missed
;;     the third sanctions-deleting effect, deescalate's, where the
;;     grievance still outlived its cause forever.
;;   - (initiated ?s ?t): the aggressor goes ON RECORD -- set by
;;     attack/strike/join-war, cleared by the war terminals
;;     (ceasefire, yield-to-pressure, surrender). condemn-aggression
;;     now refuses to condemn the on-record victim: in-conflict is
;;     symmetric, so a v14 bystander could "condemn" the invaded side
;;     -- priced in grounded worlds, free in toy ones. Wars already
;;     standing when the window opens carry no record: there both
;;     sides stay condemnable and pricing decides, so mid-war
;;     groundings behave exactly as in v14.
;;   - divert gains (not (allied ?g ?t)): a diversionary dispute is
;;     picked with a rival -- v14 let a besieged government rally its
;;     public against its own treaty ally.
;;   - concede-demand ?s ?t (CAMEO 08): coercion gets a PAYOFF -- the
;;     target buys peace: tense settles to neutral and a point of
;;     economy changes hands, no talks needed (capitulation is
;;     unilateral, yield-to-pressure's precedent). v14 pressure could
;;     never be won, only mutually defused -- occupy gave wars stakes,
;;     this gives demands theirs. Permissive by the standing idiom: no
;;     demand marker gates it; pricing decides whether the week
;;     supports a capitulation reading.
;;   - summit ?s ?t (CAMEO 03): calm weeks get a voice -- friendly
;;     diplomacy at security-neutral opens channels. talks-at-neutral
;;     was unreachable in v14 (consult starts at tense), and CAMEO
;;     roots 01-03 -- most of a quiet week's news -- had no action to
;;     spend a beat on: quiet windows could only end early or tell
;;     recover/forge-ties, never ordinary diplomacy.
;;   - ALLIANCE FRICTION: threaten and condemn-aggression
;;     additionally require the acting dyad not be allied -- the
;;     workable-terms idiom pointed the other way: just as
;;     form-alliance now refuses hostile dyads, open hostility (and
;;     formal condemnation of an ally's own war) refuses standing
;;     alliances. Allies still quarrel below the threshold; crossing
;;     it takes a renounce-alliance beat first. arm-ally runs down
;;     the economy gradient -- patrons arm clients, never the
;;     reverse. form-alliance refuses TENSE dyads too (no pacts
;;     mid-dispute -- the partners disjunct had let two tense trade
;;     partners seal mutual defense), and alliances have DWELL: one
;;     new predicate, (fresh-alliance ?s ?t), set by form-alliance/
;;     defect-to and cleared by nothing in-window, makes fresh pacts
;;     unrenounceable and undefectable -- an alliance is a
;;     commitment, not a tool the solver may form, exploit and
;;     discard inside one story.
;; v14 remains frozen as the previous reference model.
;;
;; The cumulative v7 -> v14 change history this header used to repeat
;; lives in the frozen versions' own headers (src/cameo-v14/domain.pddl
;; carries all of it); this header keeps only the durable sections.
;;
;; Standing invariants and idioms (carried from the lineage):
;;   1. Relations are SYMMETRIC BY INVARIANT: every action updates both
;;      directions of a dyad, and problems must initialise both
;;      directions to the same level. War, threats and detentes are
;;      mutual; the parameter order (?s ?t) still records who initiated
;;      the event. Preconditions read one direction only -- the
;;      invariant covers the other.
;;   2. Countries are HETEROGENEOUS via static traits: (major-power ?c)
;;      grants long-range strike reach, (adjacent ?a ?b) gates ground
;;      attack, (allied ?a ?b) lets a country side with a warring ally
;;      (back-ally) and enter the war itself (join-war),
;;      (revisionist ?c) gates who initiates disputes from neutral.
;;      Status-quo countries still escalate -- but only in response
;;      (condemn, condemn-aggression, back-ally, divert) or once a
;;      dyad is already tense.
;;   3. Strands INTERACT: sanctions, invasion, occupation and
;;      sustained offensives sow discontent in the target's
;;      population; a leader facing protests can start a foreign
;;      dispute to rally the public (diversionary escalation); the
;;      street ends wars (yield-to-pressure).
;;   4. MECHANICS VS PRICING: what this fragment cannot say (no
;;      universal preconditions) or should not forbid, the ASP
;;      plausibility layer prices instead -- mid-war demobilization,
;;      rebuilding under arms, condemnations in unrecorded wars.
;;   5. ACTION-SPLIT: no conditional effects, so price and reader
;;      discrimination live in sibling actions -- mediate/
;;      mediate-conflict, the sanction variants, provide-aid/
;;      sustain-ally, lift-sanctions/reward-reform, ceasefire/
;;      yield-to-pressure/surrender, deescalate/deescalate-relief.
;;
;; Security ladder per dyad (exactly one level holds):
;;   neutral <-> tense <-> hostile <-> in-conflict
;; (de-escalation steps require open talks; talks under hostility or
;; open conflict come from third-party mediation; open war cuts talks;
;; de-escalation is always FREE -- the exhausted party can always blink)
;; Orthogonal economic tie per dyad: (partners ?a ?b), symmetric.
;;
;; Problem conventions:
;;   - initialise every dyad's security level in BOTH directions, equal
;;   - write (adjacent ...), (allied ...) and (partners ...) both ways
;;   - write (dependent ...) ONE way only, at most one direction per pair
;;     -- it records who needs whom MORE, not trade volume
;;   - (occupies ...) may be initialised ONE way per pair where an
;;     occupation stands as the window opens; usually absent
;;   - (initiated ...) may be initialised ONE way per warring pair when
;;     the window opens mid-war and the aggressor is on record; when
;;     absent, both sides read as condemnable and pricing decides
;;   - declare one population group per country (sanctions and attacks
;;     need the target's population to exist)
;;   - initialise (economy ?c) for every country

(define (domain cameo-toy)
  (:requirements :strips :typing :negative-preconditions
                 :disjunctive-preconditions :equality :numeric-fluents)
  (:types country group)

  (:predicates
    ;; security ladder levels (mutually exclusive, symmetric by invariant)
    (neutral     ?s - country ?t - country)
    (tense       ?s - country ?t - country)
    (hostile     ?s - country ?t - country)
    (in-conflict ?s - country ?t - country)
    ;; economic track, ORTHOGONAL to the ladder (symmetric by invariant):
    ;; standing trade/economic partnership — tense + partners is legal
    (partners    ?s - country ?t - country)
    ;; diplomatic / material state
    (talks       ?s - country ?t - country)  ; symmetric by invariant
    (sanctions   ?s - country ?t - country)  ; directed: ?s sanctions ?t
    (aid         ?s - country ?t - country)  ; directed: ?s aids ?t
    (mobilized   ?a - country ?t - country)  ; directed: ?a's forces are
                                             ; massed against ?t — one
                                             ; front per pair, several
                                             ; fronts per country
    (occupies    ?a - country ?b - country)  ; directed: ?a's forces hold
                                             ; ?b's ground — seized when a
                                             ; defense collapses, returned
                                             ; by withdrawal or reconquest
                                             ; (liberate, v15); reportable
                                             ; like sanctions/aid
    (demanded    ?s - country ?t - country)  ; directed: ?s has an open
                                             ; demand standing against
                                             ; ?t — set by demand, met
                                             ; by concede-demand,
                                             ; dropped by negotiate.
                                             ; Starts false everywhere
    (appealed    ?s - country ?t - country)  ; directed: ?s has an open
                                             ; appeal for support
                                             ; standing with ?t — set by
                                             ; appeal-for-support, met
                                             ; and cleared by
                                             ; answer-appeal; while it
                                             ; stands it drives any thaw
                                             ; on the dyad (demanded
                                             ; read the other way: a
                                             ; plea, not a claim; v20).
                                             ; Starts false everywhere
    (initiated   ?s - country ?t - country)  ; directed: ?s started the
                                             ; current war with ?t — set
                                             ; by attack/strike/join-war,
                                             ; cleared by the war
                                             ; terminals; read by
                                             ; condemn-aggression (v15).
                                             ; Starts false everywhere
    (fresh-alliance ?s - country ?t - country) ; symmetric: this alliance
                                             ; was formed THIS window —
                                             ; set by form-alliance and
                                             ; defect-to, cleared by
                                             ; nothing in-window; renounce
                                             ; and defection refuse fresh
                                             ; pacts (alliance dwell,
                                             ; v15). Starts false
                                             ; everywhere, so problem
                                             ; files and the grounder
                                             ; parse unchanged
    ;; alignment — symmetric: write both ways; DYNAMIC since v11
    ;; (balancing, bandwagoning, renunciation)
    (allied      ?a - country ?b - country)
    ;; static traits (set once in :init, never changed)
    (major-power ?c - country)               ; great-power standing (the
                                             ; encodings' read: orbits,
                                             ; restraint)
    (strike-reach ?c - country)              ; long-range strike capability
                                             ; (strike's gate, v17): every
                                             ; major power plus the curated
                                             ; regional strike forces
    (adjacent    ?a - country ?b - country)  ; symmetric: write both ways
    (revisionist ?c - country)               ; initiates disputes from neutral
    (dependent   ?a - country ?b - country)  ; directed: ?a's economy leans
                                             ; on ?b — write ONE way only
                                             ; (records the asymmetry)
    ;; domestic strand
    (population-of ?p - group ?g - country)  ; static
    (discontent  ?p - group ?g - country)
    (protesting  ?p - group ?g - country)
    (repressed   ?p - group ?g - country)
    (uprising    ?p - group ?g - country)
    (reformed    ?g - country))

  (:functions
    (economy ?c - country)                   ; national capacity pool

    ;; the doctrine constants -- every numeric threshold and toll the
    ;; preconditions and effects read, named here and set once by the
    ;; driver's grounding (static: no action moves them)
    (sanctions-reach)     ; a sanctioner may stand at most this far below its target
    (mobilization-floor)  ; the chest a war footing needs
    (war-chest)           ; the chest an invasion or a war entry needs
    (strike-chest)        ; the deeper chest long-range strikes need
    (campaign-chest)      ; the chest a sustained offensive needs
    (deterrence-margin)   ; the economic edge that overrides a mobilized defender
    (spare-point)         ; patronage and concession need a point to give
    (capacity-ceiling)    ; recovery stops here: the pool's practical top
    (exhaustion)          ; the empty chest: surrender, occupation, liberation read it
    (heavy-toll)          ; what war and weaponized dependency cost a side
    (light-toll)          ; what ordinary coercion and upkeep cost
    (tribute)             ; the point that changes hands: aid, concession, occupation's squeeze
    (recovery-rate)       ; what a week of rebuilding buys
  )


  ;; CAMEO 10: Demand — a revisionist power picks a dispute
  (:action demand
    :parameters (?s ?t - country)
    :precondition (and (revisionist ?s) (neutral ?s ?t) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (demanded ?s ?t)
                 (not (neutral ?s ?t)) (not (neutral ?t ?s))))

  ;; CAMEO 10: Press demands — the ultimatum under tension: demand's
  ;; sibling (the action-split idiom, v16). Any power — revisionism
  ;; opens disputes, but pressing a claim on a dispute already open is
  ;; ordinary statecraft — lays a claim on a dyad already tense; the
  ;; claim goes on record and concede-demand can answer it. Boolean-only
  ;; effect, so the no-vacuous-steps check forbids re-pressing a
  ;; standing claim. Allies may press demands: allies quarrel below
  ;; the hostility threshold (the standing alliance-friction reading)
  ;; ...and adversaries press them a fortiori: gating on (tense) ALONE
  ;; made a rung of DE-escalation the precondition for stating a
  ;; grievance, so a hostile pair could only reach an ultimatum by first
  ;; calming down — which is how "US lifts sanctions, THEN Iran issues
  ;; its ultimatum" became the cheapest way to punch an antagonist's
  ;; clash ticket. The disjunct is the idiom expel-diplomats and cut-aid
  ;; already use. (threaten keeps its (tense) gate: its effect IS the
  ;; tense -> hostile transition, so it is the rung-climbing act.)
  (:action press-demands
    :parameters (?s ?t - country)
    :precondition (and (or (tense ?s ?t) (hostile ?s ?t))
                       (not (demanded ?s ?t))
                       (not (= ?s ?t)))
    :effect (demanded ?s ?t))

  ;; CAMEO 10/13: Diversionary escalation — a leader facing protests picks
  ;; a foreign dispute to rally the public (protest pauses, grievance
  ;; stays). The dispute is picked with a RIVAL — not a treaty ally:
  ;; rallying the street against your own alliance would rally nobody
  ;; (v15)
  (:action divert
    :parameters (?g ?t - country ?p - group)
    :precondition (and (population-of ?p ?g) (protesting ?p ?g)
                       (neutral ?g ?t) (not (allied ?g ?t)))
    :effect (and (tense ?g ?t) (tense ?t ?g)
                 (not (neutral ?g ?t)) (not (neutral ?t ?g))
                 (not (protesting ?p ?g))))

  ;; CAMEO 11: Disapprove — repression sours foreign relations
  (:action condemn
    :parameters (?s ?g - country ?p - group)
    :precondition (and (repressed ?p ?g) (neutral ?s ?g))
    :effect (and (tense ?s ?g) (tense ?g ?s)
                 (not (neutral ?s ?g)) (not (neutral ?g ?s))))

  ;; CAMEO 13: Threaten — escalation; threats cut open talks. Not
  ;; between allies (v15): the alliance must be RENOUNCED before a
  ;; dyad can cross into open hostility — allies quarrel (demand,
  ;; condemn, expel-diplomats all stay open at tense) but the
  ;; tense->hostile escalator passes through renounce-alliance
  ;; first, so a grounded ally pair that opens tense (POL-USA) tells
  ;; a renunciation arc, never a spontaneous threat
  (:action threaten
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (not (allied ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (hostile ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (talks ?s ?t)) (not (talks ?t ?s))))

  ;; CAMEO 17: Coerce — impose sanctions; economic pain breeds discontent,
  ;; costs the imposer trade, and erodes the target's war capacity. A fresh
  ;; package shaves 1 (standing regimes are priced into grounded
  ;; economies); coalitions outpace any single imposer. On a partner dyad
  ;; with a recorded dependence direction the asymmetric variants below
  ;; are forced instead — this symmetric price covers strangers, severed
  ;; dyads, and entangled peers (no dependence entry by curation).
  ;; Capacity gate: initiating needs the weight to squeeze (economy within
  ;; 2 below the target's, or better); answering a standing package from
  ;; the target is free — counter-sanctions, not initiation. A package
  ;; already on the books cannot be imposed again as news: the numeric
  ;; bite would slip re-imposition past the no-vacuous-steps check, and
  ;; the optimizer pumped exactly that (impose to answer the spine, lift
  ;; a week later for the report). Tightening is not this action.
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

  ;; CAMEO 17: Counter-sanctions — the sanctioned answers in kind,
  ;; whatever its weight: reciprocity, not leverage. The marker goes on
  ;; the record and nothing material moves — no economy dented, no
  ;; street stoked, no trade tie severed (v16 split, the action-split
  ;; idiom: impose-sanctions' old (sanctions ?t ?s) branch let Iran's
  ;; answer to Washington dent the American economy and radicalize its
  ;; street; the minnow's package is real diplomacy, so it stays, at
  ;; its true weight)
  (:action counter-sanctions
    :parameters (?s ?t - country)
    :precondition (and (hostile ?s ?t) (sanctions ?t ?s)
                       (not (sanctions ?s ?t)) (not (= ?s ?t)))
    :effect (and (sanctions ?s ?t)))

  ;; CAMEO 17: Coerce — cut off a partner that depends on you: leverage.
  ;; The severing premium falls on the dependent side (-2 vs the imposer's
  ;; -1), so a dominant partner can strangle a dependent minnow below the
  ;; war floors alone — no coalition needed. Requires the standing tie,
  ;; and shares the imposing family's no-re-imposition guard
  (:action sanction-dependent
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t))
                       (partners ?s ?t) (dependent ?t ?s))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?t) (heavy-toll))
                 (decrease (economy ?s) (light-toll))))

  ;; CAMEO 17: Coerce — sanction the partner YOU depend on: self-harm at
  ;; a premium. The imposer pays -2 to the target's -1: cutting off your
  ;; own supplier costs you more than it costs them
  (:action sanction-supplier
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t))
                       (partners ?s ?t) (dependent ?s ?t))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)
                 (not (partners ?s ?t)) (not (partners ?t ?s))
                 (decrease (economy ?s) (heavy-toll))
                 (decrease (economy ?t) (light-toll))))

  ;; CAMEO 17: Targeted sanctions — the imposing family's TENSE
  ;; sibling (the action-split idiom, v19): Magnitsky-style measures
  ;; aimed at elites, short of decoupling. Sanctions news is everyday
  ;; fare on merely-tense dyads, but the whole imposing family gated
  ;; on hostile — the record's commonest root-17 story had no telling
  ;; below the threshold. Tense ONLY: at hostile the heavier family
  ;; applies, so the split stays crisp and the measured package never
  ;; undercuts the priced one. The marker goes on the books and the
  ;; target's street sours; the trade tie is NOT severed and no
  ;; economy moves (counter-sanctions' precedent: a package can be
  ;; real diplomacy at little material weight). Boolean-only effects,
  ;; so the no-vacuous-steps check forbids re-imposition with no
  ;; numeric loophole. The standing relief arcs already read the
  ;; marker: lift-sanctions below hostility, deescalate-relief if the
  ;; dyad escalates first — and a standing package blocks new ties
  ;; (relief first, ties second), exactly as the heavy regimes do
  (:action targeted-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (tense ?s ?t) (population-of ?p ?t)
                       (not (sanctions ?s ?t)) (not (= ?s ?t)))
    :effect (and (sanctions ?s ?t) (discontent ?p ?t)))

  ;; CAMEO 15: Exhibit force posture — guns vs butter, per front. ?t is
  ;; the AIMING: forces are massed against ?t specifically, and only
  ;; deter (and enable war) on that front. A country can open several
  ;; fronts, one beat and one economy point each — every front is an
  ;; army group. The per-front guard closes the padding gap: numeric
  ;; effects exempt an action from the no-vacuous-steps check, so
  ;; re-mobilizing an open front would be admissible padding
  (:action mobilize
    :parameters (?a ?t - country)
    :precondition (and (hostile ?a ?t) (not (mobilized ?a ?t))
                       (>= (economy ?a) (mobilization-floor)) (not (= ?a ?t)))
    :effect (and (mobilized ?a ?t)
                 (decrease (economy ?a) (light-toll))))

  ;; CAMEO 15: Back an ally — the POLITICAL move: side with a warring
  ;; ally by jumping the ladder straight to hostility with the aggressor
  ;; (from neutral or tense standing; deleting a level that does not hold
  ;; is a no-op, so both are cleared unconditionally). The military entry
  ;; is join-war, below.
  (:action back-ally
    :parameters (?x ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (allied ?x ?t)
                       (not (allied ?x ?s))
                       (or (neutral ?x ?s) (tense ?x ?s)))
    :effect (and (hostile ?x ?s) (hostile ?s ?x)
                 (not (neutral ?x ?s)) (not (neutral ?s ?x))
                 (not (tense ?x ?s)) (not (tense ?s ?x))))

  ;; CAMEO 19: Join an ally's war — the third war-entry gate: no shared
  ;; border or strike range needed, the alliance is the road in. Same
  ;; ladder mechanics and deterrence margin as attack/strike — an ally
  ;; without the margin against a mobilized aggressor is deterred from
  ;; direct entry and can only fund the war (provide-aid): patrons fund,
  ;; peers fight. A second front breeds war-weariness in the aggressor.
  ;; The entry goes on record: ?x initiated against ?s (v15)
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

  ;; CAMEO 19: Fight — ground assault, needs a shared border, a funded war
  ;; chest, and either an unmobilized target or a clear economic margin
  ;; (deterrence); war is mutual, cuts talks, costs both sides, and
  ;; invasion breeds discontent in the target. The aggression goes on
  ;; record: (initiated ?s ?t), cleared when the war ends (v15)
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

  ;; CAMEO 19: Fight — long-range strike, strike-reach powers only (no
  ;; border needed, higher price tag); same consequences, deterrence
  ;; gate and aggression record as attack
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

  ;; CAMEO 19: Sustained offensive — grinding an ongoing war: cheaper for
  ;; the attacker than for the target, sows war-weariness; unaffordable
  ;; once the war chest empties, which is how wars burn out
  (:action offensive
    :parameters (?s ?t - country ?p - group)
    :precondition (and (in-conflict ?s ?t) (mobilized ?s ?t)
                       (population-of ?p ?t)
                       (>= (economy ?s) (campaign-chest)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?s) (light-toll))
                 (decrease (economy ?t) (heavy-toll))))

  ;; CAMEO 20: Use unconventional mass violence — the taxonomy's
  ;; darkest root (v20): mass violence against the population, in
  ;; open war or under occupation. No chest floor and no cost to the
  ;; perpetrator — collapsing forces commit atrocities, which is
  ;; exactly what makes them cheap militarily; the price is carried
  ;; entirely by the ENVELOPE (the standing mechanics-vs-pricing
  ;; idiom): root 20 prices at the record's rarity cap in any
  ;; ordinary week, plus the taxonomy's top severity offset, so the
  ;; beat is tellable only where the record actually reports such
  ;; violence — and even there one beat crowds the story's whole
  ;; rarity budget. The blow radicalizes the population and lands a
  ;; heavy toll; the grave-move pricing (kick-when-down) reads it
  ;; like any top-rung act
  (:action atrocity
    :parameters (?s ?t - country ?p - group)
    :precondition (and (or (in-conflict ?s ?t) (occupies ?s ?t))
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) (heavy-toll))))

  ;; CAMEO 04: Consult — open talks
  (:action consult
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (not (= ?s ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))

  ;; CAMEO 045: Mediate — a third party on workable terms with both sides
  ;; (security-neutral, or a trade partner: friends of the wallet broker
  ;; too) re-opens talks under hostility. Workable terms are workable on
  ;; the LADDER too (v15): a broker hostile or at war with either side
  ;; does not qualify, however good the trade — partners survives
  ;; threaten, so v14 admitted hostile brokers through the partners
  ;; branch
  (:action mediate
    :parameters (?m ?s ?t - country)
    :precondition (and (hostile ?s ?t) (not (= ?s ?t))
                       (or (neutral ?m ?s) (partners ?m ?s))
                       (not (hostile ?m ?s)) (not (in-conflict ?m ?s))
                       (or (neutral ?m ?t) (partners ?m ?t))
                       (not (hostile ?m ?t)) (not (in-conflict ?m ?t))
                       ;; standing (v6): the broker must be a trade partner of
                       ;; at least one side -- real skin in the game, not a
                       ;; passing neutral -- so mediation is not spun up
                       ;; gratuitously to farm breadth
                       (or (partners ?m ?s) (partners ?m ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))

  ;; CAMEO 046: Mediate during open conflict — third party re-opens talks;
  ;; same workable-terms reading as mediate, ladder included (v15)
  (:action mediate-conflict
    :parameters (?m ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (not (= ?s ?t))
                       (or (neutral ?m ?s) (partners ?m ?s))
                       (not (hostile ?m ?s)) (not (in-conflict ?m ?s))
                       (or (neutral ?m ?t) (partners ?m ?t))
                       (not (hostile ?m ?t)) (not (in-conflict ?m ?t))
                       ;; standing (v6): the broker must be a trade partner of
                       ;; at least one side -- real skin in the game, not a
                       ;; passing neutral -- so mediation is not spun up
                       ;; gratuitously to farm breadth
                       (or (partners ?m ?s) (partners ?m ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))

  ;; CAMEO 087: Ceasefire — de-escalate in-conflict -> hostile (requires
  ;; talks); free: the exhausted party can always blink. The war leaves
  ;; the record: the aggressor mark clears with the war (v15)
  (:action ceasefire
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (hostile ?t ?s)
                 (not (in-conflict ?s ?t)) (not (in-conflict ?t ?s))
                 (not (initiated ?s ?t)) (not (initiated ?t ?s))))

  ;; CAMEO 08: Yield — de-escalate hostile -> tense (requires talks).
  ;; This is the no-package branch of the split (v15): where the
  ;; yielder's own sanctions stand, the step down is deescalate-relief,
  ;; below, which lifts them and calms the street they radicalized
  (:action deescalate
    :parameters (?s ?t - country)
    :precondition (and (hostile ?s ?t) (talks ?s ?t)
                       (not (sanctions ?s ?t)) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))))

  ;; CAMEO 08: Yield with relief — deescalate's sibling (the action-split
  ;; idiom, v15): the yielder steps down AND lifts its standing package,
  ;; and the relief calms the street — v14 gave lift-sanctions and
  ;; reward-reform this reading but deescalate's side-effect relief
  ;; still left the grievance to outlive its cause. Same approximation
  ;; as those two: one relief clears the discontent whatever mix of
  ;; causes sowed it
  (:action deescalate-relief
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (talks ?s ?t)
                       (sanctions ?s ?t) (population-of ?p ?t)
                       (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))

  ;; CAMEO 05: Engage in diplomatic cooperation — de-escalate tense ->
  ;; neutral. Mutual settlement withdraws any standing claims (v16):
  ;; open demands in either direction are dropped with the dispute
  ;; (deleting an absent fluent is a no-op)
  (:action negotiate
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (talks ?s ?t) (not (= ?s ?t)))
    :effect (and (neutral ?s ?t) (neutral ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (demanded ?s ?t)) (not (demanded ?t ?s))))

  ;; CAMEO 07: Provide aid — the OPENING transfer: a material gesture
  ;; that establishes the economic tie (partners) without moving the
  ;; security ladder. Wartime patronage is sustain-ally, below (the
  ;; action-split idiom: directed mobilization gives the wartime
  ;; branch a front parameter the opening gesture has no use for)
  (:action provide-aid
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (partners ?s ?t))
                       (not (sanctions ?s ?t)) (not (sanctions ?t ?s))
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (aid ?s ?t)
                 (partners ?s ?t) (partners ?t ?s)
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))

  ;; CAMEO 07: Sustain an ally — wartime patronage: the tap stays open
  ;; only while the receiver has forces massed on some front (?adv is
  ;; the front being funded), so there is no peacetime aid-spam.
  ;; Patronage runs down the economy gradient (v16), arm-ally's rule:
  ;; patrons fund clients, never the reverse. Not against the patron's
  ;; own treaty ally (v18, alliance friction): bankrolling a front
  ;; aimed at a country you are sworn to defend passes through
  ;; renounce-alliance first, like every other crossing
  ;; (numeric effects exempt an action from the no-vacuous-steps
  ;; check; the narrative repetition cap bounds the rest)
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

  ;; CAMEO 02: Appeal for support — the plea goes on record (v20):
  ;; the non-coercive mirror of demand. A power facing a
  ;; hostile-or-worse adversary publicly appeals to a third party it
  ;; is on workable terms with; (appealed ?s ?t) is demanded read
  ;; the other way — a plea, not a claim — met and cleared by
  ;; answer-appeal, and read by the driver menu while it stands: the
  ;; appeal is a REASON for any later thaw on the dyad, not just a
  ;; beat. Appealing to the adversary's own ally is not forbidden
  ;; (Kyiv appeals to Beijing) — pricing decides how that reads.
  ;; Boolean-only effect, so the no-vacuous-steps check forbids
  ;; re-appealing while the plea stands; appeals to SEVERAL powers
  ;; are separate beats on separate dyads
  (:action appeal-for-support
    :parameters (?s ?t ?adv - country)
    :precondition (and (or (hostile ?s ?adv) (in-conflict ?s ?adv))
                       (not (appealed ?s ?t))
                       (not (hostile ?s ?t)) (not (in-conflict ?s ?t))
                       (not (= ?s ?t)) (not (= ?t ?adv)) (not (= ?s ?adv)))
    :effect (appealed ?s ?t))

  ;; CAMEO 07: Answer an appeal — the plea's payoff (v20):
  ;; provide-aid's sibling (the action-split idiom), freed of the
  ;; neutral gate by the appeal on record — aid to a TENSE friend
  ;; was unreachable (provide-aid opens ties at neutral,
  ;; sustain-ally needs a standing front), so the embattled power's
  ;; appeal answered in aid — the era's commonest patronage arc —
  ;; was untellable. Same material shape as provide-aid: the tie is
  ;; minted (adding a held fluent is a no-op), the tribute moves,
  ;; and the appeal is met and cleared. Workable terms and the
  ;; relief-first rule still hold: no answering across hostility or
  ;; a sanctions wall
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

  ;; CAMEO 06: Engage in material cooperation — two countries at
  ;; security-neutral partner up mutually, no patronage gradient; gives
  ;; calm futures a real positive move. Boolean-only effects, so the
  ;; no-vacuous-steps check (plus the guard) forbids re-forging. A
  ;; standing sanctions regime in either direction blocks the tie
  ;; (and provide-aid alike): decoupling is not papered over —
  ;; relief first, ties second
  (:action forge-ties
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (partners ?s ?t))
                       (not (sanctions ?s ?t)) (not (sanctions ?t ?s))
                       (not (= ?s ?t)))
    :effect (and (partners ?s ?t) (partners ?t ?s)))

  ;; CAMEO 0872: Demobilize — stand down one front. Boolean delete
  ;; only, so the no-vacuous-steps check allows it once per open front
  ;; and the justification anchor is the outcome (a stand-down that
  ;; lasts to the horizon is a mark; one that is re-mobilized over was
  ;; a flip-flop and reads as such). A full stand-down is one beat per
  ;; front — which is how it reads in the news, too. Mid-war
  ;; stand-downs are priced, not forbidden here (the standing
  ;; mechanics-vs-pricing idiom).
  (:action demobilize
    :parameters (?a ?t - country)
    :precondition (and (mobilized ?a ?t) (not (= ?a ?t)))
    :effect (not (mobilized ?a ?t)))

  ;; CAMEO 06: Recover — peacetime rebuilding: +1 economy per beat,
  ;; up to the grounded scale's ceiling (v16): capacity saturates at
  ;; 10, so recover is for the damaged, not a free pump.
  ;; "No forces massed against ANYONE" is a universal this fragment
  ;; cannot state over the directed fluent, so the guns-vs-butter gate
  ;; lives in the pricing layer (the standing mechanics-vs-pricing
  ;; idiom): rebuilding while forces are massed is legal and priced,
  ;; and the narrative repetition cap bounds recover spam.
  (:action recover
    :parameters (?c - country)
    :precondition (and (<= (economy ?c) (capacity-ceiling)))
    :effect (and (increase (economy ?c) (recovery-rate))))

  ;; CAMEO 0841: Ease sanctions — explicit relief by the imposer, once
  ;; the dyad has cooled below hostility. The landmark event resolution
  ;; futures were missing: v7 sanctions could only die as a side effect
  ;; of the TARGET's deescalate. Relief calms the street the package
  ;; radicalized — the discontent clears with the regime (an
  ;; approximation: one relief clears it whatever mix of causes sowed
  ;; it; deleting an absent fluent is a no-op)
  (:action lift-sanctions
    :parameters (?s ?t - country ?p - group)
    :precondition (and (sanctions ?s ?t) (population-of ?p ?t)
                       (not (hostile ?s ?t)) (not (in-conflict ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))

  ;; CAMEO 19: Skirmish — a limited clash between hostile neighbors:
  ;; war-like texture without war. The ladder stays where it is, the
  ;; target pays a point of economy — and the clash radicalizes the
  ;; target's public (discontent), so an incident can be ANSWERED:
  ;; protest, crackdown, diversion and condemnation all become
  ;; reachable children of a border clash instead of the clash being
  ;; narratively terminal. Sub-threshold violence needs no
  ;; mobilization and no deterrence margin — that is what makes it an
  ;; incident and not an attack.
  (:action skirmish
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t) (adjacent ?s ?t)
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) (light-toll))))

  ;; CAMEO 18: Covert operation — the shadow war: skirmish's
  ;; non-adjacent sibling (the action-split idiom, v18). Sabotage,
  ;; cyber attacks, deniable strikes: war-like texture between
  ;; hostile powers that share no border, without war — the move a
  ;; non-adjacent hostile dyad was missing between words and war
  ;; (skirmish needs the border, strike opens the war). Same
  ;; sub-threshold doctrine as skirmish: no mobilization, no
  ;; deterrence margin, no ladder move — deniability is what keeps
  ;; it an incident and not an attack. The target pays a point of
  ;; economy and the blow radicalizes its public, so the incident
  ;; can be ANSWERED (protest, crackdown, diversion, condemnation —
  ;; skirmish's readers). Adjacent rivals may run covert campaigns
  ;; too; the envelope discriminates the siblings by root — border
  ;; clashes read as root 19, covert action as root 18 — priced by
  ;; what the week's record actually shows
  (:action covert-op
    :parameters (?s ?t - country ?p - group)
    :precondition (and (hostile ?s ?t)
                       (population-of ?p ?t) (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) (light-toll))))

  ;; CAMEO 16: Reduce relations — expel diplomats: cut the channels
  ;; without climbing the ladder (threaten escalates AND cuts talks;
  ;; expulsion signals displeasure in place). Requires standing talks:
  ;; expelling from a dyad with no channels would change nothing
  (:action expel-diplomats
    :parameters (?s ?t - country)
    :precondition (and (talks ?s ?t) (not (= ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t)))
    :effect (and (not (talks ?s ?t)) (not (talks ?t ?s))))

  ;; CAMEO 07: Arm an ally — the patron puts a threatened ally on a
  ;; war footing at its own expense: the client gets the posture
  ;; without paying mobilize's cost — deterrence bought from outside.
  ;; ?adv is the licensing adversary (like mobilize's ?t): the ally
  ;; must actually be threatened for the arms to flow. The arming
  ;; runs DOWN the economy gradient (v15): patrons arm clients,
  ;; never the reverse — without the gate the solver armed the
  ;; United States twice. Equal-economy peers cannot arm each other;
  ;; their aid flows through provide-aid/sustain-ally instead. And
  ;; not against the patron's own treaty ally (v18, alliance
  ;; friction): massing one ally's forces against another you are
  ;; still sworn to defend passes through renounce-alliance first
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

  ;; CAMEO 07: Arm a partner — arm-ally's TREATY-FREE sibling (the
  ;; action-split idiom, v19): security assistance to a threatened
  ;; trade partner that is no treaty ally — the defining patronage
  ;; pattern of the era (arming Kyiv before the invasion, arming
  ;; Taipei: no alliance on the books, and sustain-ally only funds a
  ;; front already standing). Same gates as arm-ally with the
  ;; alliance license swapped for the partner tie: (not (allied ?s
  ;; ?t)) keeps the split crisp — allies go through arm-ally. The
  ;; workable-terms idiom guards the dyad itself: partners survives
  ;; hostility (the US-China shape), and arming a partner you are
  ;; hostile or at war with is no patronage. The arming still runs
  ;; DOWN the economy gradient, and never against the patron's own
  ;; treaty ally (v18's friction guard, carried over)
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

  ;; CAMEO 057: Form an alliance — BALANCING: two countries on
  ;; workable terms align against a shared threat. The threat
  ;; parameter is the cause — both members must be hostile-or-worse
  ;; with ?c — so a formed alliance always has a reason the plot
  ;; machinery can read. Workable terms are workable on the LADDER
  ;; too (v15): partners survives threaten, so v14 let two mutually
  ;; HOSTILE trade partners ally — the allied-and-hostile sibling of
  ;; the allied-and-at-war state v14 closed. And no pacts
  ;; MID-DISPUTE (v15): tense is excluded outright — the partners
  ;; disjunct let two tense trade partners seal mutual defense (a
  ;; tense USA-CHN allied against Iran in a grounded run). No pacts
  ;; through a sanctions wall either (v18): a standing package in
  ;; either direction survives the dyad's cooling, and decoupling is
  ;; not papered over — relief first, ties second, forge-ties and
  ;; provide-aid's rule. The pact goes on record as fresh (alliance
  ;; dwell): formed this window, not renounceable this window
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

  ;; CAMEO 16: Defect — BANDWAGONING: ?a abandons its alliance with
  ;; ?b for a clearly stronger patron it already trades with —
  ;; defection follows the money. The old dyad's ladder is untouched:
  ;; souring is its own (priced) story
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

  ;; CAMEO 16: Renounce an alliance — an alliance does not survive a
  ;; live dispute: either member can formally end it once the dyad is
  ;; tense or worse. Fresh pacts are exempt (alliance dwell, v15):
  ;; an alliance formed this window cannot be walked out of this
  ;; window — without the gate the solver formed, exploited and
  ;; renounced a pact in five beats, an alliance that left no trace
  ;; on the report
  (:action renounce-alliance
    :parameters (?a ?b - country)
    :precondition (and (allied ?a ?b) (not (= ?a ?b))
                       (not (fresh-alliance ?a ?b))
                       (or (tense ?a ?b) (hostile ?a ?b)
                           (in-conflict ?a ?b)))
    :effect (and (not (allied ?a ?b)) (not (allied ?b ?a))))

  ;; CAMEO 14: Protest
  (:action protest
    :parameters (?p - group ?g - country)
    :precondition (and (population-of ?p ?g) (discontent ?p ?g))
    :effect (protesting ?p ?g))

  ;; CAMEO 175: Use repression
  (:action crackdown
    :parameters (?g - country ?p - group)
    :precondition (protesting ?p ?g)
    :effect (and (repressed ?p ?g) (not (protesting ?p ?g))))

  ;; CAMEO 08: Yield — concede to protesters
  (:action concede
    :parameters (?g - country ?p - group)
    :precondition (protesting ?p ?g)
    :effect (and (reformed ?g)
                 (not (protesting ?p ?g))
                 (not (discontent ?p ?g))))

  ;; CAMEO 01: Promise reforms — the statement act with real
  ;; mechanics (v20): the empty-promise protest defusal. The
  ;; government answers the street with words alone — the protests
  ;; pause, the grievance STAYS: concede's verbal sibling (the
  ;; action-split idiom — no reform, no relief, nothing material
  ;; moves). Protest now has three answers: yield (concede), force
  ;; (crackdown), words. The promise-then-nothing scam arc tells
  ;; itself — the discontent stands, so the protests can return,
  ;; and a promise kept is simply concede told later
  (:action promise-reforms
    :parameters (?g - country ?p - group)
    :precondition (protesting ?p ?g)
    :effect (not (protesting ?p ?g)))

  ;; CAMEO 08: Yield to pressure — the street ends wars: a government
  ;; at war, facing protests at home, takes the ceasefire because of
  ;; the pressure (ceasefire's mechanics, a domestic reader — the
  ;; action-split idiom). No talks needed: capitulation to the street
  ;; is unilateral. The protests persist — peace does not itself
  ;; clear the grievance. The aggressor mark clears with the war (v15)
  (:action yield-to-pressure
    :parameters (?g ?t - country ?p - group)
    :precondition (and (in-conflict ?g ?t)
                       (population-of ?p ?g) (protesting ?p ?g)
                       (not (= ?g ?t)))
    :effect (and (hostile ?g ?t) (hostile ?t ?g)
                 (not (in-conflict ?g ?t)) (not (in-conflict ?t ?g))
                 (not (initiated ?g ?t)) (not (initiated ?t ?g))))

  ;; CAMEO 14: Rise up — a crackdown that fails radicalizes: protest
  ;; under standing repression boils over into open uprising. The
  ;; point of no return on the domestic ladder. (Named rise-up: UP
  ;; requires action and fluent names to be distinct)
  (:action rise-up
    :parameters (?p - group ?g - country)
    :precondition (and (population-of ?p ?g) (protesting ?p ?g)
                       (repressed ?p ?g))
    :effect (and (uprising ?p ?g)
                 (not (protesting ?p ?g))))

  ;; CAMEO 14: The government falls — the uprising resolves in
  ;; collapse: a new leadership reforms, the unrest clears, and the
  ;; turmoil costs a point of economy
  (:action government-falls
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (uprising ?p ?g))
    :effect (and (reformed ?g)
                 (not (uprising ?p ?g))
                 (not (discontent ?p ?g))
                 (not (repressed ?p ?g))
                 (decrease (economy ?g) (light-toll))))

  ;; CAMEO 11: Disapprove — bystander response to war: a third country
  ;; on neutral terms with a warring party turns against it. No
  ;; alliance needed (that is back-ally) and no repression needed
  ;; (that is condemn): aggression itself is the cause. One rung only
  ;; — outrage opens the road (threaten, impose-sanctions follow), it
  ;; does not jump the ladder. The on-record VICTIM cannot be the
  ;; target (v15): in-conflict is symmetric, so without the guard a
  ;; bystander could condemn the invaded side. Wars with no record
  ;; (standing when the window opened) stay condemnable both ways —
  ;; there the envelope decides, as before. And the condemner may
  ;; not be the aggressor's own ALLY (alliance friction): a treaty
  ;; ally that wants to break with the war renounces the alliance
  ;; first — no arming a war at one beat and formally condemning it
  ;; at the next. And the condemner may not be the VICTIM's own enemy
  ;; (v16): outrage is alignment — a power hostile to or at war with
  ;; the invaded party does not take to the rostrum for it (the
  ;; objective stack had found Israel condemning a war on Iran to be
  ;; the cheapest grounded relation-mover on the board)
  (:action condemn-aggression
    :parameters (?x ?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (neutral ?x ?s)
                       (not (allied ?x ?s))
                       (not (initiated ?t ?s))
                       (not (hostile ?x ?t))
                       (not (in-conflict ?x ?t)))
    :effect (and (tense ?x ?s) (tense ?s ?x)
                 (not (neutral ?x ?s)) (not (neutral ?s ?x))))

  ;; CAMEO 09: Open an investigation — condemn-aggression's judicial
  ;; sibling (the action-split idiom, v20): a neutral bystander opens
  ;; a formal inquiry into a warring power's conduct, and relations
  ;; sour one rung. Gated on the aggressor being ON RECORD —
  ;; (initiated ?s ?t) POSITIVELY, not merely the victim excluded:
  ;; investigations follow documented aggression, while condemnation
  ;; stays available for unrecorded wars, where pricing decides.
  ;; Same bystander guards as condemn-aggression (v16): no
  ;; investigating your own treaty ally without renouncing first,
  ;; and no rostrum for the victim's own enemies. The envelope
  ;; discriminates the siblings by root — 11 is outrage, 09 is
  ;; process — priced by what the week's record shows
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

  ;; CAMEO 0873: Surrender — the military war terminal: a warring side
  ;; whose war chest is empty capitulates unilaterally (ceasefire's
  ;; mechanics, a battlefield reader — the action-split idiom). No
  ;; talks and no protests needed: collapse is its own reason. The
  ;; loser's front stands down with the capitulation, which exposes it
  ;; to the deterrence gate's surprise-attack branch — the victor's
  ;; restraint is priced, not forced. The aggressor mark clears with
  ;; the war (v15)
  (:action surrender
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (<= (economy ?s) (exhaustion))
                       (not (= ?s ?t)))
    :effect (and (hostile ?s ?t) (hostile ?t ?s)
                 (not (in-conflict ?s ?t)) (not (in-conflict ?t ?s))
                 (not (mobilized ?s ?t))
                 (not (initiated ?s ?t)) (not (initiated ?t ?s))))

  ;; CAMEO 125: Reject mediation — wartime talks fail: either
  ;; belligerent walks out of the mediated channel (mediate-conflict
  ;; is the only way talks exist during open war). The wartime sibling
  ;; of expel-diplomats, which stops at hostile — displeasure
  ;; signalled, the war kept
  (:action reject-mediation
    :parameters (?s ?t - country)
    :precondition (and (in-conflict ?s ?t) (talks ?s ?t)
                       (not (= ?s ?t)))
    :effect (and (not (talks ?s ?t)) (not (talks ?t ?s))))

  ;; CAMEO 175: Crush the uprising — the state wins: the uprising is
  ;; put down by force and the street is back under standing
  ;; repression, at a point of economy. The discontent survives — a
  ;; crushed rising settles nothing, so the protest cycle can reignite
  (:action crush-uprising
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (uprising ?p ?g))
    :effect (and (repressed ?p ?g)
                 (not (uprising ?p ?g))
                 (decrease (economy ?g) (light-toll))))

  ;; CAMEO 081: Ease repression — explicit relief on the domestic
  ;; ratchet (the domestic lift-sanctions): a government not currently
  ;; facing the street lifts its standing repression. Amnesty under
  ;; live protest or uprising would be concession, not relief — those
  ;; readers are concede and government-falls
  (:action ease-repression
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (repressed ?p ?g)
                       (not (protesting ?p ?g)) (not (uprising ?p ?g)))
    :effect (not (repressed ?p ?g)))

  ;; CAMEO 162: Reduce or stop aid — the tap gets a shutoff: a patron
  ;; cuts off a client once the dyad sours. The coercion rung below
  ;; sanctions: the tie ends, nothing else moves
  (:action cut-aid
    :parameters (?s ?t - country)
    :precondition (and (aid ?s ?t) (not (= ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t)
                           (in-conflict ?s ?t)))
    :effect (not (aid ?s ?t)))

  ;; CAMEO 16: Cut ties — cut-aid's PARTNERS sibling (v19): the
  ;; deliberate decoupling. A standing partnership is wound down once
  ;; the dyad sours — no sanctions regime needed. Severing was
  ;; reachable only as a side effect of the imposing family or of war
  ;; entry, so de-risking, the era's signature economic story, read
  ;; as nothing at all. The coercion rung below sanctions on the
  ;; economic track: the tie ends both ways, nothing else moves.
  ;; Either partner may cut, whatever the gradient — diversifying
  ;; away from a supplier is decoupling too. Boolean-only effects,
  ;; so the no-vacuous-steps check forbids re-severing; rebuilding
  ;; the tie is forge-ties' arc, back at neutral
  (:action cut-ties
    :parameters (?s ?t - country)
    :precondition (and (partners ?s ?t) (not (= ?s ?t))
                       (or (tense ?s ?t) (hostile ?s ?t)
                           (in-conflict ?s ?t)))
    :effect (and (not (partners ?s ?t)) (not (partners ?t ?s))))

  ;; CAMEO 0841: Reward reform — the payoff event: the imposer lifts
  ;; sanctions on a target that reformed, even under standing
  ;; hostility. lift-sanctions' complement (the action-split idiom):
  ;; below hostility the plain relief applies, at hostile-or-worse
  ;; only reform buys it — the sanctions-strangle arc's terminal.
  ;; Like lift-sanctions, relief calms the street
  (:action reward-reform
    :parameters (?s ?t - country ?p - group)
    :precondition (and (sanctions ?s ?t) (reformed ?t)
                       (population-of ?p ?t)
                       (or (hostile ?s ?t) (in-conflict ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (not (sanctions ?s ?t))
                 (not (discontent ?p ?t))))

  ;; CAMEO 192: Occupy territory — wars get stakes: seizure when the
  ;; defense collapses. Needs the war, the front (you occupy with the
  ;; army you have pointed there), the border (majors can strike from
  ;; range but occupation is a ground act), and a defender whose war
  ;; chest is empty — surrender's gate, read from the other side.
  ;; No occupier floor: the army is already there. Occupation
  ;; radicalizes the occupied public. The seizure now has readers on
  ;; both sides (v15): exploit-occupation makes holding pay, liberate
  ;; and withdraw end it — by force and by grace respectively
  (:action occupy
    :parameters (?s ?t - country ?p - group)
    :precondition (and (in-conflict ?s ?t) (mobilized ?s ?t)
                       (adjacent ?s ?t) (population-of ?p ?t)
                       (not (occupies ?s ?t))
                       (<= (economy ?t) (exhaustion)))
    :effect (and (occupies ?s ?t)
                 (discontent ?p ?t)))

  ;; CAMEO 0874: Withdraw — return the seized ground once the
  ;; shooting has stopped: the material concession de-escalation was
  ;; missing, and resolution futures' landmark. Gated on the war
  ;; being over (withdrawal under fire would be retreat — a
  ;; different event this fragment does not tell). The VOLUNTARY
  ;; ending of an occupation; the contested one is liberate (v15).
  ;; SPLIT since v18 (the deescalate/deescalate-relief pattern):
  ;; this is the calm-street branch — one population group per
  ;; country by convention, so the guard states it; where the
  ;; occupation's discontent still stands, the step out is
  ;; withdraw-relief, below
  (:action withdraw
    :parameters (?s ?t - country ?p - group)
    :precondition (and (occupies ?s ?t) (population-of ?p ?t)
                       (not (discontent ?p ?t))
                       (not (in-conflict ?s ?t)) (not (= ?s ?t)))
    :effect (not (occupies ?s ?t)))

  ;; CAMEO 0874: Withdraw with relief — withdraw's sibling (the
  ;; action-split idiom, v18): the occupier leaves AND the occupied
  ;; street stands down. v14 taught lift-sanctions and reward-reform
  ;; that relief calms the street, v15 taught deescalate — but the
  ;; occupation's own ending never learned it: withdraw deleted the
  ;; occupation and left the discontent it had sown standing
  ;; forever, so an ended occupation could never close its arc. Same
  ;; approximation as the other reliefs: one relief clears the
  ;; discontent whatever mix of causes sowed it
  (:action withdraw-relief
    :parameters (?s ?t - country ?p - group)
    :precondition (and (occupies ?s ?t) (population-of ?p ?t)
                       (discontent ?p ?t)
                       (not (in-conflict ?s ?t)) (not (= ?s ?t)))
    :effect (and (not (occupies ?s ?t))
                 (not (discontent ?p ?t))))

  ;; CAMEO 172: Backslide — the reforms are rolled back: (reformed ?g)
  ;; stops being a one-way eternal mark, and the reneging re-sows
  ;; discontent — so reform, collect the relief (reward-reform),
  ;; renege is a tellable scam, and the rolled-back-reforms report
  ;; line becomes reachable
  (:action backslide
    :parameters (?g - country ?p - group)
    :precondition (and (population-of ?p ?g) (reformed ?g))
    :effect (and (not (reformed ?g))
                 (discontent ?p ?g)))

  ;; CAMEO 19: Liberate — occupy's mirror, the RECONQUEST (v15): the
  ;; occupied drives the occupier out once the war is back on, its
  ;; forces point at the occupier, and the occupier's war chest is
  ;; empty — occupy's collapse gate, read from the other side. No
  ;; border needed: the fight is on the liberator's own soil. No
  ;; cost: the grinding that emptied the occupier's chest was
  ;; attack/offensive's job — this beat is the ground changing hands.
  ;; Boolean delete only, so the no-vacuous-steps check allows it
  ;; once per standing occupation
  (:action liberate
    :parameters (?s ?t - country)
    :precondition (and (occupies ?t ?s) (in-conflict ?s ?t)
                       (mobilized ?s ?t) (<= (economy ?t) (exhaustion))
                       (not (= ?s ?t)))
    :effect (not (occupies ?t ?s)))

  ;; CAMEO 17: Exploit the occupation — holding ground pays (v15):
  ;; the occupier squeezes the held economy, a point a beat, taken
  ;; rather than burned — and the squeeze radicalizes the occupied
  ;; public. Occupation stops being a free-standing mark: it drains
  ;; the occupied while it stands, funds the occupier, and hands the
  ;; plot machinery a repeatable reason the occupied's arc bends
  ;; toward unrest or reconquest. Numeric effects exempt it from the
  ;; no-vacuous-steps check; the narrative repetition cap bounds the
  ;; squeeze, and the occupied economy may go negative (collapse)
  (:action exploit-occupation
    :parameters (?s ?t - country ?p - group)
    :precondition (and (occupies ?s ?t) (population-of ?p ?t)
                       (not (= ?s ?t)))
    :effect (and (discontent ?p ?t)
                 (decrease (economy ?t) (tribute))
                 (increase (economy ?s) (tribute))))

  ;; CAMEO 08: Concede to a demand — coercion's payoff (v15): the
  ;; target buys peace below the war threshold. Unlike negotiate
  ;; (mutual, talks-brokered, free) the concession is UNILATERAL and
  ;; MATERIAL: no talks needed — capitulation is unilateral,
  ;; yield-to-pressure's precedent — and a point of economy changes
  ;; hands, so the ladder settles in the winner's favor and the win
  ;; is on the books. Gated on the record (v16): the concession
  ;; answers a STANDING DEMAND — (demanded ?t ?s) — and satisfies
  ;; it; v15's permissive reading ("pricing decides") let peace be
  ;; bought from countries that had demanded nothing. The floor
  ;; keeps the concession voluntary: an empty treasury cannot buy
  ;; peace
  (:action concede-demand
    :parameters (?s ?t - country)
    :precondition (and (tense ?s ?t) (demanded ?t ?s)
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (neutral ?s ?t) (neutral ?t ?s)
                 (not (tense ?s ?t)) (not (tense ?t ?s))
                 (not (demanded ?t ?s))
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))

  ;; CAMEO 08: Concede under duress — concede-demand's HOSTILE
  ;; sibling (the action-split idiom, v18): the target folds to an
  ;; ultimatum without a de-escalation first. v16 let claims be
  ;; pressed on hostile dyads (press-demands) but the answering move
  ;; gated on tense, so a hostile pair's demand -> concession arc
  ;; ran through the mediated talks the fold itself makes
  ;; unnecessary. Same mechanics one rung up: UNILATERAL and
  ;; MATERIAL — no talks needed (capitulation is unilateral,
  ;; yield-to-pressure's precedent), the standing demand is met and
  ;; cleared, a point of economy changes hands, and the ladder
  ;; settles ONE rung in the winner's favor (hostile -> tense; the
  ;; tense -> neutral settling remains concede-demand's). The floor
  ;; keeps the concession voluntary: an empty treasury cannot buy
  ;; peace
  (:action concede-under-duress
    :parameters (?s ?t - country)
    :precondition (and (hostile ?s ?t) (demanded ?t ?s)
                       (>= (economy ?s) (spare-point)) (not (= ?s ?t)))
    :effect (and (tense ?s ?t) (tense ?t ?s)
                 (not (hostile ?s ?t)) (not (hostile ?t ?s))
                 (not (demanded ?t ?s))
                 (decrease (economy ?s) (tribute))
                 (increase (economy ?t) (tribute))))

  ;; CAMEO 03: Summit — calm weeks get a voice (v15): friendly
  ;; diplomacy at security-neutral opens channels. talks-at-neutral
  ;; was unreachable before (consult starts at tense), and CAMEO
  ;; roots 01-03 — most of a quiet week's news — had no action to
  ;; spend a beat on, so quiet windows could only end early or tell
  ;; recover/forge-ties. Boolean-only effects, so the
  ;; no-vacuous-steps check (plus the guard) forbids re-summiting a
  ;; dyad whose channels already stand; the channels close only by
  ;; escalation (threaten) or expulsion, as everywhere else
  (:action summit
    :parameters (?s ?t - country)
    :precondition (and (neutral ?s ?t) (not (talks ?s ?t))
                       (not (= ?s ?t)))
    :effect (and (talks ?s ?t) (talks ?t ?s)))
)
