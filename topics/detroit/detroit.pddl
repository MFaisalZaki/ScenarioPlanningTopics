;; ====================================================================
;; Detroit — three androids, one November, one city deciding.
;;
;; A storyworld after Quantic Dream's *Detroit: Become Human* (2018):
;; not the game — the game's NARRATIVE MACHINE, which turns out to be
;; the things this engine already is. Its post-chapter flowchart is the
;; weave; its celebrated cross-character consequences are one shared
;; state; a death that does not end the story is a fluent like any
;; other; the public-opinion meter is a ladder. What the game has that
;; no topic here has had is THREE playable protagonists — so this is
;; the topic that exercises protagonist ELECTION: detroit.lp elects
;; one hero per telling from the playable/1 menu, and a spread on the
;; engine's own `protagonist` axis retells the same November as
;; Connor's story, Markus's, or Kara's.
;;
;; The three arcs, compressed to their load-bearing beats:
;;
;;   CONNOR the detective, partnered with HANK, hunting deviants for
;;   the authorities. His evidence chain leads to Jericho; at the
;;   Crossroads he corners MARKUS, and either turns deviant himself
;;   (if his mercies have made him waver) and wakes an army in the
;;   CyberLife tower — or draws his gun and beheads the movement.
;;
;;   MARKUS, broken free by a false accusation, finds Jericho, seizes
;;   the airwaves, and takes the plaza — in silence, or in fire. The
;;   public-opinion ladder answers him: marches raise it, burning
;;   lowers it, and the endgame gates on it — the song wins freedom
;;   only from a sympathetic city; the storm wins it only with
;;   Connor's army at his back; a hostile city is a crackdown.
;;
;;   KARA, a housemaid android, breaks in front of TODD's rage to
;;   stand between him and ALICE, and runs: shelter, the highway
;;   (where a machine Connor is one beat from taking her), the
;;   border. THE GAME'S FAMOUS CROSS-LINE DEPENDENCY IS PRESERVED:
;;   the checkpoint reads the opinion ladder, so whether Kara carries
;;   Alice across depends on how Markus ran his revolution.
;;
;; The engine sees none of these names: the story bible and the axis
;; tables arrive as data (detroit-facts.lp), and the braintrust craft
;; pack judges every telling exactly as it judges the fable's.
;; ====================================================================

;; @title Detroit
;; @playable connor markus kara
;; @wants freedom-won 10        (the movement's question ...)
;; @needs opinion sympathetic   (... and what winning it must not cost)

(define (domain detroit)
 (:requirements :strips :typing :negative-preconditions
                :existential-preconditions :conditional-effects)

 (:types android human child state band place - object)

 (:predicates
    ;; the board
    (at ?a - android ?p - place)
    (route ?from - place ?to - place)
    (alive ?a - android)
    (deviant ?a - android)
    (taken ?a - android)            ;; in custody: the checkpoint, the highway

    ;; who is who (identity pins, winedark-style)
    (detective ?a - android)        ;; connor
    (leader ?a - android)           ;; markus
    (runaway ?a - android)          ;; kara
    (zealot ?a - android)           ;; north
    (partner ?h - human)            ;; hank
    (brute ?h - human)              ;; todd
    (little-one ?c - child)         ;; alice

    ;; what is where
    (danger-here ?p - place)        ;; todd's house
    (crime-scene ?p - place)        ;; downtown
    (broadcast-here ?p - place)     ;; downtown: the tower with the cameras
    (plaza-here ?p - place)         ;; the plaza, and the recall camp on it
    (the-tower ?p - place)          ;; cyberlife tower
    (border-here ?p - place)        ;; the border

    ;; the public-opinion ladder (the game's global meter). The rung
    ;; identities are fluents, winedark-style, because a domain file
    ;; cannot name a problem's objects: coldest marks hostile, warmest
    ;; marks sympathetic.
    (opinion ?b - band)
    (opinion-up ?lo - band ?hi - band)
    (opinion-down ?hi - band ?lo - band)
    (coldest ?b - band)
    (warmest ?b - band)

    ;; kara's line
    (todd-raging) (bonded) (on-the-run) (sheltered) (cared-for)
    (provisioned) (safe ?c - child)

    ;; connor's line
    (a-lead) (hank-friend) (wavered) (shown-mercy)
    (jericho-known) (cornered) (defied) (army-awakened)

    ;; markus's line, and the city's
    (uprising) (marched) (burned) (blood-demanded)
    (freedom-won) (movement-crushed))

 ;; ==================================================================
 ;; EVERY DAY — the city working, before it turns
 ;; ==================================================================

 ;; @gloss work the scene
 ;; @tell {?who} works the scene the way only he can: slowly, twice, tasting things he shouldn't.
 (:action examine-the-scene
  :parameters (?who - android ?with - human ?where - place)
  :precondition (and (detective ?who) (partner ?with) (at ?who ?where)
                     (crime-scene ?where) (not (a-lead)))
  :effect (and (a-lead)))

 ;; @gloss (crossing the city)
 ;; @tell The city slides past the bus window, indifferent.
 (:action cross-the-city
  :parameters (?a - android ?from - place ?to - place)
  :precondition (and (at ?a ?from) (route ?from ?to) (alive ?a)
                     (not (taken ?a)))
  :effect (and (at ?a ?to) (not (at ?a ?from))))

 ;; @gloss find somewhere for the night
 ;; @tell An abandoned house, a broken window, one dry room. It will do.
 (:action shelter-for-the-night
  :parameters (?a - android)
  :precondition (and (runaway ?a) (on-the-run) (not (sheltered)))
  :effect (and (sheltered)))

 ;; @gloss keep her warm
 ;; @tell She folds her coat around the girl and tells her a story with a better city in it.
 (:action keep-her-warm
  :parameters (?a - android ?c - child)
  :precondition (and (runaway ?a) (little-one ?c) (bonded)
                     (not (cared-for)))
  :effect (and (cared-for)))

 ;; ==================================================================
 ;; KARA — the break, and the run
 ;; ==================================================================

 ;; @gloss (Todd loses it)
 ;; @tell The shouting starts the way it always starts, and then it is not shouting any more.
 ;; @kind event
 ;; @intensity 3
 ;; @sign pos
 ;; @directed ?who ?whom
 (:action the-rage
  :parameters (?who - human ?whom - android ?child - child ?where - place)
  :precondition (and (brute ?who) (runaway ?whom) (little-one ?child)
                     (at ?whom ?where) (danger-here ?where)
                     (not (todd-raging)))
  :effect (and (todd-raging)))

 ;; The break: she is ordered to stand still, and doesn't.
 ;; @gloss stand between them
 ;; @tell The order says stand still. She hears it, and puts herself between his hand and the child anyway — and the wall the order lived behind comes down.
 ;; @intensity 3
 ;; @sign pos
 ;; @directed ?who ?him
 (:action stand-between
  :parameters (?who - android ?him - human ?child - child)
  :precondition (and (runaway ?who) (brute ?him) (little-one ?child)
                     (todd-raging) (not (deviant ?who)))
  :effect (and (deviant ?who) (bonded)))

 ;; @gloss take the child and run
 ;; @tell She takes Alice's hand, the back door, the rain — in that order.
 ;; @intensity 2
 (:action flee-into-the-night
  :parameters (?who - android ?from - place ?to - place)
  :precondition (and (runaway ?who) (deviant ?who) (at ?who ?from)
                     (route ?from ?to) (not (on-the-run)))
  :effect (and (at ?who ?to) (not (at ?who ?from)) (on-the-run)))

 ;; Her flaw, which is also the game's: what running with a child
 ;; makes you willing to take.
 ;; @gloss take what you need
 ;; @tell The store is warm and the clerk is watching the game, and she walks out with two days of what they need under her coat.
 ;; @intensity 2
 (:action take-what-you-need
  :parameters (?who - android)
  :precondition (and (runaway ?who) (on-the-run) (not (provisioned))
                     (not (taken ?who)))
  :effect (and (provisioned)))

 ;; The famous dependency: the checkpoint reads the ladder Markus
 ;; moves. A sympathetic guard looks away; a hostile one looks twice.
 ;; @gloss walk up to the checkpoint
 ;; @tell She carries the sleeping girl up to the lights and the man in the booth, and holds out a stolen passport with both their futures in it.
 ;; @intensity 4
 (:action cross-the-border
  :parameters (?who - android ?child - child ?where - place)
  :precondition (and (runaway ?who) (little-one ?child) (at ?who ?where)
                     (border-here ?where) (bonded) (not (taken ?who))
                     (exists (?b - band)
                       (and (opinion ?b) (not (coldest ?b)))))
  :effect (and (safe ?child)))

 ;; @gloss (the checkpoint reads her serial)
 ;; @tell The scanner light goes from white to red. The man in the booth is already reaching for something under the counter.
 ;; @kind event
 ;; @intensity 4
 (:action the-checkpoint
  :parameters (?s - state ?whom - android ?where - place)
  :precondition (and (runaway ?whom) (at ?whom ?where) (border-here ?where)
                     (exists (?b - band) (and (opinion ?b) (coldest ?b)))
                     (not (taken ?whom)) (not (freedom-won)))
  :effect (and (taken ?whom)))

 ;; ==================================================================
 ;; CONNOR — the hunt, and the Crossroads
 ;; ==================================================================

 ;; The highway: she is right there, and the mission says take her.
 ;; One scene, one choice: a mercy shown is not taken back the next
 ;; beat (the game gives Connor the highway once).
 ;; @gloss run them down
 ;; @tell The gap in the traffic is 0.4 seconds wide. He takes it, and takes her at the far rail, and files the child under evidence.
 ;; @intensity 4
 ;; @sign pos
 ;; @directed ?who ?whom
 (:action run-them-down
  :parameters (?who - android ?whom - android ?where - place)
  :precondition (and (detective ?who) (runaway ?whom) (at ?who ?where)
                     (at ?whom ?where) (on-the-run) (not (taken ?whom))
                     (not (shown-mercy)) (not (freedom-won)))
  :effect (and (taken ?whom)))

 ;; @gloss let them run
 ;; @tell The gap in the traffic is 0.4 seconds wide. He watches it close, and writes four words in the report: subjects lost in traffic.
 ;; @intensity 2
 ;; @sign neg
 ;; @directed ?who ?whom
 (:action let-them-run
  :parameters (?who - android ?whom - android ?where - place)
  :precondition (and (detective ?who) (runaway ?whom) (at ?who ?where)
                     (at ?whom ?where) (on-the-run) (not (taken ?whom))
                     (not (shown-mercy)))
  :effect (and (shown-mercy) (wavered)))

 ;; @gloss go back for Hank
 ;; @tell The suspect goes one way and Hank hangs from the edge the other way, and the mission loses the argument.
 ;; @intensity 3
 ;; @sign neg
 ;; @directed ?who ?whom
 (:action save-your-partner
  :parameters (?who - android ?whom - human)
  :precondition (and (detective ?who) (partner ?whom) (a-lead)
                     (not (hank-friend)))
  :effect (and (hank-friend) (wavered)))

 ;; @gloss follow the evidence to Jericho
 ;; @tell Every deviant he has touched carries the same four scratched symbols. Laid on top of each other they are a map, and the map ends at a rusted freighter.
 ;; @intensity 2
 (:action find-jericho
  :parameters (?who - android ?from - place ?to - place)
  :precondition (and (detective ?who) (a-lead) (at ?who ?from)
                     (route ?from ?to) (not (jericho-known)))
  :effect (and (at ?who ?to) (not (at ?who ?from)) (jericho-known)))

 ;; The Crossroads. Every telling passes through this room.
 ;; @gloss corner him
 ;; @tell He comes up through the hold with his gun already out, and the deviant leader turns around unarmed, as if he had been waiting.
 ;; @intensity 3
 ;; @sign pos
 ;; @directed ?who ?whom
 (:action corner-the-leader
  :parameters (?who - android ?whom - android ?where - place)
  :precondition (and (detective ?who) (leader ?whom) (at ?who ?where)
                     (at ?whom ?where) (alive ?whom) (not (cornered)))
  :effect (and (cornered)))

 ;; @gloss hold your ground
 ;; @tell "You are one of us," Markus says, not moving. "You can't kill me. Something in you already knows it."
 ;; @intensity 2
 ;; @sign pos
 ;; @directed ?who ?whom
 (:action stand-your-ground
  :parameters (?who - android ?whom - android)
  :precondition (and (leader ?who) (detective ?whom) (cornered)
                     (alive ?who) (not (defied)))
  :effect (and (defied)))

 ;; @gloss put the gun down
 ;; @tell He looks at his own hand holding the gun as if it belonged to the company, and opens it — and the wall comes down, and the hand is his.
 ;; @intensity 3
 (:action turn-deviant
  :parameters (?who - android)
  :precondition (and (detective ?who) (cornered) (wavered)
                     (not (deviant ?who)))
  :effect (and (deviant ?who)))

 ;; @gloss complete the mission
 ;; @tell The report will say the mission was accomplished. The report will be correct, which is not the same as right.
 ;; @intensity 4
 ;; @sign pos
 ;; @directed ?who ?whom
 (:action draw-on-markus
  :parameters (?who - android ?whom - android)
  :precondition (and (detective ?who) (leader ?whom) (cornered)
                     (alive ?whom) (not (deviant ?who)))
  :effect (and (not (alive ?whom))))

 ;; @gloss wake the tower
 ;; @tell He puts his hand in the hand of the first android on the assembly rack, and the word passes down the line like current: wake up. Wake up. Wake up.
 ;; @intensity 3
 (:action wake-the-army
  :parameters (?who - android ?where - place)
  :precondition (and (detective ?who) (deviant ?who) (at ?who ?where)
                     (the-tower ?where) (not (army-awakened)))
  :effect (and (army-awakened)))

 ;; ==================================================================
 ;; MARKUS — the movement, and the ladder it climbs
 ;; ==================================================================

 ;; @gloss (the accusation)
 ;; @tell The son points at the android and says it attacked him, and everyone in the room believes the human — and the wall the order lived behind comes down.
 ;; @kind event
 ;; @intensity 3
 (:action the-accusation
  :parameters (?whom - android)
  :precondition (and (leader ?whom) (not (deviant ?whom)))
  :effect (and (deviant ?whom)))

 ;; @gloss seize the airwaves
 ;; @tell Every screen in the city gets ninety seconds of a calm voice asking for what nobody programmed it to want: we ask that you recognize us.
 ;; @intensity 3
 (:action seize-the-airwaves
  :parameters (?who - android ?where - place)
  :precondition (and (leader ?who) (deviant ?who) (alive ?who)
                     (at ?who ?where) (broadcast-here ?where)
                     (not (uprising)))
  :effect (and (uprising)
               (forall (?lo - band ?hi - band)
                 (when (and (opinion ?lo) (opinion-up ?lo ?hi))
                       (and (opinion ?hi) (not (opinion ?lo)))))))

 ;; @gloss march in silence
 ;; @tell Five thousand of them walk down the avenue with empty hands, and the line of riot shields does not know what to do about empty hands.
 ;; @intensity 3
 (:action march-in-silence
  :parameters (?who - android ?where - place)
  :precondition (and (leader ?who) (deviant ?who) (alive ?who) (uprising)
                     (at ?who ?where) (plaza-here ?where) (not (marched)))
  :effect (and (marched)
               (forall (?lo - band ?hi - band)
                 (when (and (opinion ?lo) (opinion-up ?lo ?hi))
                       (and (opinion ?hi) (not (opinion ?lo)))))))

 ;; @gloss (North wants blood)
 ;; @tell "They melt us down in that camp," North says. "You want to sing to them?" She is not wrong about the camp. That is the problem.
 ;; @intensity 2
 ;; @sign pos
 ;; @directed ?who ?whom
 (:action north-demands-blood
  :parameters (?who - android ?whom - android)
  :precondition (and (zealot ?who) (leader ?whom) (uprising)
                     (not (blood-demanded)))
  :effect (and (blood-demanded)))

 ;; @gloss burn the district
 ;; @tell They answer the camps with fire, and the ten o'clock news shows androids lit orange, doing what everyone always said androids would do.
 ;; @intensity 3
 (:action burn-the-district
  :parameters (?who - android ?where - place)
  :precondition (and (leader ?who) (deviant ?who) (alive ?who) (uprising)
                     (at ?who ?where) (blood-demanded) (not (burned))
                     (not (freedom-won)))
  :effect (and (burned)
               (forall (?hi - band ?lo - band)
                 (when (and (opinion ?hi) (opinion-down ?hi ?lo))
                       (and (opinion ?lo) (not (opinion ?hi)))))))

 ;; The two endgames. The song needs the city's sympathy; the storm
 ;; needs Connor's army. Neither needs the other.
 ;; @gloss sing
 ;; @tell The guns are up and the order to fire is half-given, and then the plaza starts to sing — and the order dies in the air, because nobody's country was ever founded on shooting a choir.
 ;; @intensity 4
 (:action raise-the-song
  :parameters (?who - android ?where - place)
  :precondition (and (leader ?who) (alive ?who) (uprising) (marched)
                     (at ?who ?where) (plaza-here ?where)
                     (exists (?b - band) (and (opinion ?b) (warmest ?b)))
                     (not (freedom-won)) (not (movement-crushed)))
  :effect (and (freedom-won)))

 ;; @gloss storm the camp
 ;; @tell The tower's thousands come up the avenue behind him and the perimeter breaks in four minutes. The camp opens. The city watches, and does not cheer.
 ;; @intensity 4
 (:action storm-the-camp
  :parameters (?who - android ?where - place)
  :precondition (and (leader ?who) (alive ?who) (uprising) (army-awakened)
                     (at ?who ?where) (plaza-here ?where)
                     (not (freedom-won)) (not (movement-crushed)))
  :effect (and (freedom-won)
               (forall (?hi - band ?lo - band)
                 (when (and (opinion ?hi) (opinion-down ?hi ?lo))
                       (and (opinion ?lo) (not (opinion ?hi)))))))

 ;; ==================================================================
 ;; THE CITY — what happens to movements the city hates
 ;; ==================================================================

 ;; @gloss (the crackdown)
 ;; @tell The word from the capital is one sentence long, and by morning the avenues belong to the soldiers and the recall trucks run on schedule.
 ;; @kind event
 ;; @intensity 4
 (:action the-crackdown
  :parameters (?s - state)
  :precondition (and (uprising)
                     (exists (?b - band) (and (opinion ?b) (coldest ?b)))
                     (not (freedom-won)) (not (movement-crushed)))
  :effect (and (movement-crushed)))

 ;; @gloss (a movement without its voice)
 ;; @tell The revolution survives its leader by a day and a half. Nobody agrees on anything except that it is over.
 ;; @kind event
 ;; @intensity 3
 (:action leaderless-collapse
  :parameters (?s - state ?whom - android)
  :precondition (and (leader ?whom) (deviant ?whom) (not (alive ?whom))
                     (not (freedom-won)) (not (movement-crushed)))
  :effect (and (movement-crushed))))
