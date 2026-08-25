;; ====================================================================
;; The Fable — a harbour, a little tug, and a cup she wants.
;;
;; The demonstration world for the braintrust craft pack: the smallest
;; storyworld on which EVERY rule in craft/ has something to bite. It
;; is shaped like a Pixar short on purpose — a flawed hero with a want
;; and a need, a rival, an old friend, a storm, and a choice at the
;; climax that cannot serve both — because the pack's claim is that the
;; shape is rules, and rules can be stated once, generically, and only
;; the NOUNS authored here.
;;
;; The story bible (fable-facts.lp) says which of these schemas are the
;; hero's comfort zone, which enact her flaw, which keep the harbour's
;; "every day", what she wants (the cup) and what she needs (to be
;; wanted here), and which lines the world can end on. The prose lives
;; in narration.py, one passage per schema, exactly as winedark does it.
;;
;; SCRAP is a little harbour tug who wants to win the regatta cup and
;; be somebody. BARNACLE is the old ferry she mends moorings for.
;; SLEEK is the yacht who thinks tugs are furniture. THE NORTHER and
;; THE TIDE are the world: they act, but they are nobody — not agents,
;; not principals, just weather with intentions.
;;
;; The load-bearing beats, for reading the pack's judgments back:
;;   mend-the-mooring   the "every day" kindness — and the standing
;;                      mark that later makes pull-him-free an EARNED
;;                      rescue (rule 19's good half)
;;   the-tide-lifts-you the same rescue unearned: nothing the hero did
;;                      supports it, so it is deus ex machina and the
;;                      luck budget (default 0) refuses it
;;   shave-the-sands    the flaw: the hot engine it leaves standing is
;;                      what the sands and the norther later read —
;;                      trouble downstream of the flaw, flaw_bites yes
;;   tow-him-in         the need beat at the climax: it saves the old
;;                      ferry and (when the race is on) loses the race
;; ====================================================================

;; @title The Fable
;; @hero scrap
;; @wants cup-won 8
;; @wants trusted 10
;; @ties favour rival

(define (domain fable)
 (:requirements :strips :typing :negative-preconditions
                :existential-preconditions :conditional-effects)

 (:types boat weather place - object
         tug ferry yacht - boat)

 (:predicates
    ;; the board
    (at ?b - boat ?p - place)
    (home-port ?p - place)          ;; the harbour: moorings, the line, the cup
    (seaway ?p - place)             ;; open water: where races and storms are
    (fairway ?from - place ?to - place)

    ;; who the weather is
    (gale ?w - weather)             ;; the norther: it rises, it breaks things
    (sets ?w - weather)             ;; the tide: it takes you and lifts you

    ;; standing relations (the tie fluents)
    (favour ?b - boat)              ;; ?b owes Scrap one — the mended mooring
    (rival ?b - boat)               ;; ?b and Scrap have history

    ;; the harbour's day
    (warmed-up)                     ;; she has run her practice turn
    (regatta-on)                    ;; the notice is up — the world turned
    (stung)                         ;; Sleek's taunt landed
    (boasted)                       ;; and was answered
    (talked-about)                  ;; the harbour has noticed her

    ;; the race
    (entered) (rounded) (race-lost) (cup-won)

    ;; the storm, and what it costs
    (storm)
    (foundering ?b - boat)
    (engine-hot)                    ;; the flaw's residue — what the sands read
    (aground) (wrecked)

    ;; the close
    (trusted)                       ;; the harbour knows what she is worth
    (passed-him-by))                ;; and this she carries either way

 ;; ==================================================================
 ;; EVERY DAY — the equilibrium the incident will break
 ;; ==================================================================

 ;; @gloss run your turn
 ;; @tell She runs her practice turn between the moorings, neat as a stitch.
 (:action practice-turn
  :parameters (?who - tug ?where - place)
  :precondition (and (at ?who ?where) (home-port ?where) (not (warmed-up)))
  :effect (and (warmed-up)))

 ;; The kindness that pays for the ending: `favour` is a standing mark
 ;; the hero wrote, and rule 19 reads exactly that when the old ferry
 ;; later pulls her off the sands.
 ;; @gloss see to his mooring
 ;; @tell She noses along Barnacle's mooring and makes the worn line fast.
 (:action mend-the-mooring
  :parameters (?who - tug ?whose - ferry)
  :precondition (and (not (favour ?whose))
                     (exists (?p - place) (and (at ?who ?p) (home-port ?p))))
  :effect (and (favour ?whose)))

 ;; @gloss (the channel, the ordinary way)
 ;; @tell She takes the channel the way you are supposed to take it.
 (:action steam
  :parameters (?who - tug ?from - place ?to - place)
  :precondition (and (at ?who ?from) (fairway ?from ?to)
                     (not (aground)) (not (wrecked)))
  :effect (and (at ?who ?to) (not (at ?who ?from))))

 ;; ==================================================================
 ;; ONE DAY — the notice goes up
 ;; ==================================================================

 ;; @gloss (the notice goes up)
 ;; @tell Sleek posts the regatta notice where every boat in the harbour will read it.
 (:action challenge-the-harbour
  :parameters (?who - yacht)
  :precondition (and (not (regatta-on))
                     (exists (?p - place) (and (at ?who ?p) (home-port ?p))))
  :effect (and (regatta-on)))

 ;; @gloss (Sleek has opinions)
 ;; @tell "A tug," Sleek says, to nobody in particular, "is furniture that smokes."
 ;; @intensity 2
 ;; @sign pos
 ;; @directed ?who ?whom
 (:action taunt
  :parameters (?who - yacht ?whom - tug)
  :precondition (and (regatta-on) (rival ?who) (not (stung)))
  :effect (and (stung)))

 ;; @gloss say the thing back
 ;; @tell She says she has pulled bigger boats than him off the sands, which is true, and loudly.
 ;; @intensity 2
 ;; @sign pos
 ;; @directed ?who ?at
 (:action boast
  :parameters (?who - tug ?at - yacht)
  :precondition (and (stung) (not (boasted)) (not (wrecked)))
  :effect (and (boasted) (talked-about)))

 ;; @gloss enter the race
 ;; @tell She puts her name on the list. The harbour reads it twice.
 (:action enter-the-race
  :parameters (?who - tug)
  :precondition (and (regatta-on) (not (entered)) (not (wrecked))
                     (exists (?p - place) (and (at ?who ?p) (home-port ?p))))
  :effect (and (entered)))

 ;; ==================================================================
 ;; THE FLAW — showing off across the sands at low water
 ;; ==================================================================

 ;; @gloss shave the sands
 ;; @tell She cuts across the sands at low water with her engine screaming, because people are watching.
 ;; @intensity 3
 (:action shave-the-sands
  :parameters (?who - tug ?from - place ?to - place)
  :precondition (and (at ?who ?from) (home-port ?from) (fairway ?from ?to)
                     (not (engine-hot)) (not (aground)) (not (wrecked)))
  :effect (and (at ?who ?to) (not (at ?who ?from))
               (engine-hot) (talked-about)))

 ;; ==================================================================
 ;; THE RACE, AND THE STORM
 ;; ==================================================================

 ;; @gloss round the point
 ;; @tell She rounds the point with the fleet behind her, which has never happened to anyone's knowledge.
 ;; @intensity 2
 (:action round-the-point
  :parameters (?who - tug ?where - place)
  :precondition (and (at ?who ?where) (seaway ?where) (entered)
                     (not (rounded)) (not (aground)) (not (wrecked)))
  :effect (and (rounded)))

 ;; @gloss (the glass falls)
 ;; @tell The norther comes down the coast with no appointment and no manners.
 ;; @kind event
 ;; @intensity 3
 (:action the-norther-rises
  :parameters (?wind - weather)
  :precondition (and (gale ?wind) (not (storm)))
  :effect (and (storm)))

 ;; Coincidence INTO trouble — rule 19 charges nothing for this.
 ;; @gloss (the old ferry founders)
 ;; @tell Barnacle takes a sea over the bow and stops answering his own engine.
 ;; @kind event
 ;; @intensity 3
 (:action the-ferry-founders
  :parameters (?wind - weather ?whom - ferry)
  :precondition (and (gale ?wind) (storm) (not (foundering ?whom))
                     (exists (?p - place) (and (at ?whom ?p) (seaway ?p))))
  :effect (and (foundering ?whom)))

 ;; The need beat. When the race is on, taking the tow costs it —
 ;; the want and the need on one board, and one beat to choose.
 ;; @gloss take the tow
 ;; @tell She puts the line on Barnacle and pulls for home with the whole sea against her.
 ;; @intensity 4
 ;; @sign neg
 ;; @directed ?who ?whom
 (:action tow-him-in
  :parameters (?who - tug ?whom - ferry ?from - place ?home - place)
  :precondition (and (foundering ?whom) (at ?who ?from) (at ?whom ?from)
                     (seaway ?from) (home-port ?home)
                     (not (aground)) (not (wrecked)))
  :effect (and (not (foundering ?whom))
               (at ?who ?home) (at ?whom ?home)
               (not (at ?who ?from)) (not (at ?whom ?from))
               (trusted)
               (when (entered) (race-lost))))

 ;; @gloss hold your course
 ;; @tell She looks at him once and puts her bow back on the line.
 ;; @intensity 3
 ;; @sign pos
 ;; @directed ?who ?whom
 (:action stand-on
  :parameters (?who - tug ?whom - ferry ?from - place ?home - place)
  :precondition (and (foundering ?whom) (at ?who ?from) (seaway ?from)
                     (home-port ?home) (entered)
                     (not (aground)) (not (wrecked)))
  :effect (and (at ?who ?home) (not (at ?who ?from)) (passed-him-by)))

 ;; @gloss take the cup
 ;; @tell They give her the cup on the harbour steps, and she is very gracious about it, for a tug.
 ;; @intensity 3
 (:action take-the-cup
  :parameters (?who - tug ?where - place)
  :precondition (and (at ?who ?where) (home-port ?where) (entered) (rounded)
                     (regatta-on) (not (race-lost)) (not (wrecked)))
  :effect (and (cup-won)))

 ;; ==================================================================
 ;; THE SANDS — where the flaw catches up
 ;; ==================================================================

 ;; Reads the flaw's own residue (engine-hot): trouble downstream of
 ;; the flaw, which is what the flaw_bites axis watches for.
 ;; @gloss (the sands take her)
 ;; @tell The hot engine dies where the water is thinnest, and the tide sets her on the sands.
 ;; @kind event
 ;; @intensity 3
 (:action the-sands-take-you
  :parameters (?tide - weather ?whom - tug)
  :precondition (and (sets ?tide) (engine-hot) (not (aground)) (not (wrecked))
                     (exists (?p - place) (and (at ?whom ?p) (seaway ?p))))
  :effect (and (aground)))

 ;; The CHEAT: an exogenous rise that no beat of the hero's supports.
 ;; Rule 19 prices it into the luck pool, whose cap is zero — so this
 ;; schema exists and is never told. Raise -c luck_budget=6 to watch
 ;; it come back.
 ;; @gloss (the tide is kind)
 ;; @tell The tide comes back and lifts her off, free, for no reason at all.
 ;; @kind event
 ;; @intensity 1
 (:action the-tide-lifts-you
  :parameters (?tide - weather ?whom - tug)
  :precondition (and (sets ?tide) (aground))
  :effect (and (not (aground))))

 ;; The EARNED version of the same rescue: it leans on `favour`, a
 ;; standing mark the hero's own mend-the-mooring beat wrote.
 ;; @gloss (Barnacle remembers his mooring)
 ;; @tell The old ferry comes out into the weather and pulls her off the way she once made his line fast: without being asked.
 ;; @intensity 2
 ;; @sign neg
 ;; @directed ?who ?whom
 (:action pull-him-free
  :parameters (?who - ferry ?whom - tug)
  :precondition (and (aground) (favour ?who) (not (foundering ?who)))
  :effect (and (not (aground))))

 ;; @gloss (the norther finishes it)
 ;; @tell The norther finds the hot engine and the thin water at the same time, and that is that.
 ;; @kind event
 ;; @intensity 4
 (:action the-norther-breaks-you
  :parameters (?wind - weather ?whom - tug)
  :precondition (and (gale ?wind) (storm) (engine-hot) (not (wrecked))
                     (exists (?p - place) (and (at ?whom ?p) (seaway ?p))))
  :effect (and (wrecked))))
