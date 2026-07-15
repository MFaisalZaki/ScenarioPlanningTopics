%% =====================================================================
%% realism.lp — actor- and dyad-aware pricing of WAR events.
%% =====================================================================
%%
%% THE IDEA. plausibility.lp prices MOVE TYPES (aid uphill, sanctions
%% while broke, ...) but is blind to WHO does WHAT to WHOM: before this
%% file existed, "Russia launches long-range strikes against the United
%% States" enumerated on the plausible frontier at cost 0 — legal under
%% the mechanics, optimal under the move-type costs, absurd as a likely
%% future. This file adds the missing dimension: every war event is
%% priced by the identity of its dyad and its initiator, so cold-start
%% wars, status-quo aggressors, direct great-power wars, wars on targets
%% under a great power's alliance shield, wars on one's own allies or
%% inside a standing aid relationship, and wars against one's own trading
%% partners all drift out of the "likely" tier and into "possible" /
%% "tail risk" — still enumerable (tail risks are the point of scenario
%% planning!), no longer presented as the default story.
%%
%% HOW. Penalties are penalty(Tag, Weight) atoms feeding plausibility.lp's
%% shared #minimize (see there for why reification instead of weak
%% constraints, and for the weight scale the tier bands are calibrated
%% against). They never change what counts as a distinct behaviour
%% class, only how plausible its best telling is. The rules stack by
%% design: a status-quo major power attacking a major-power trading
%% partner from a cold start collects every applicable charge.
%%
%% The dyad facts come from three sources, in increasing freshness:
%%   - initialState/2   — the world model's standing relations/traits;
%%   - holds/3          — the unfolding story's own state, for the charges
%%                        that must see mid-scenario changes (a tie forged
%%                        or severed inside the horizon);
%%   - gdeltGold/3      — optional, injected by the driver from the
%%                        grounding's statistics sidecar: the OBSERVED
%%                        event-signal heat of each dyad, read in BOTH
%%                        directions — warmth charges wars on
%%                        cooperative-leaning dyads, friction discounts
%%                        the cold-start gradient (absent on toy or
%%                        snapshot-only runs, and everything degrades
%%                        gracefully to the initialState picture).

%% ---- initial-state probes (symmetric relations: match either order) ---
%% Relations are stored in both directions by the grounding, but probes
%% below look dyads up in whatever order the war event names them —
%% initRelation normalises by matching either orientation. majorPower/revisionist read
%% the static one-argument traits.

initRelation(N, A, B) :- initialState(variable((N, A, B)), value(variable((N, A, B)), true)).
initRelation(N, A, B) :- initialState(variable((N, B, A)), value(variable((N, B, A)), true)).

majorPower(C) :- initialState(variable(("major_power", C)), value(variable(("major_power", C)), true)).
revisionist(C) :- initialState(variable(("revisionist", C)), value(variable(("revisionist", C)), true)).

%% ---- war events (arities cover the or-branch compiled variants) -------
%% warEvent: ANY war event on the dyad (S attacks/strikes/joins-against R) —
%% the subject of the dyad-level charges. warInitiation: war INITIATION only
%% (attack/strike); join_war is excluded there because joining an ally's
%% standing war is defensive — the initiator charge belongs to whoever
%% started it. Matching by baseOf across three occurs-arities, exactly as
%% in signature.lp's arc rules.

warBase("attack"). warBase("strike"). warBase("join_war").
warEvent(S, R, T) :- occurs(action((N, S, R)), T),       baseOf(N, B), warBase(B).
warEvent(S, R, T) :- occurs(action((N, S, R, _)), T),    baseOf(N, B), warBase(B).
warEvent(S, R, T) :- occurs(action((N, S, R, _, _)), T), baseOf(N, B), warBase(B).

initiationBase("attack"). initiationBase("strike").
warInitiation(S, R, T) :- occurs(action((N, S, R)), T),       baseOf(N, B), initiationBase(B).
warInitiation(S, R, T) :- occurs(action((N, S, R, _)), T),    baseOf(N, B), initiationBase(B).
warInitiation(S, R, T) :- occurs(action((N, S, R, _, _)), T), baseOf(N, B), initiationBase(B).

%% ---- cold-start gradient (3 per missing rung) --------------------------
%% WHY: wars between countries that were at peace a week ago are rarer
%% than flare-ups of standing confrontations, and the more diplomatic
%% distance a dyad had to cover inside one horizon, the less likely the
%% telling. The charge prices the JOURNEY by where the dyad STARTED:
%% opened hostile or already at war +0 (the confrontation predates the
%% scenario), opened tense +3 (one rung climbed), opened neutral +6
%% (the full ladder inside the window).
%%
%% HOW: startedHot/startedTense classify the dyad's initial level; the three penalty rules
%% have mutually exclusive bodies (startedTense, else gdeltFriction, else neither, all
%% under not startedHot), so exactly one charge fires per war event on a
%% non-hot dyad. gdeltFriction/2 is the GDELT sidecar's friction verdict (defined
%% with goldstein/3 below): a dyad the ladder quantised "neutral" but whose
%% event signal already reads confrontational has observably climbed a
%% rung the initial state cannot see, so it pays the tense rate — the
%% data sharpens the gradient downward exactly as gdeltWarm sharpens it upward.
%% Charged per event: a dyad attacked twice from a cold start pays
%% twice — a flare, settle, re-flare arc is doubly odd.

startedHot(A, B)  :- initRelation("hostile", A, B).
startedHot(A, B)  :- initRelation("in_conflict", A, B).
startedTense(A, B) :- initRelation("tense", A, B).

penalty((coldStart, S, R, T), 3) :- warEvent(S, R, T), not startedHot(S, R), startedTense(S, R).
penalty((coldStart, S, R, T), 3) :- warEvent(S, R, T), not startedHot(S, R), not startedTense(S, R), gdeltFriction(S, R).
penalty((coldStart, S, R, T), 6) :- warEvent(S, R, T), not startedHot(S, R), not startedTense(S, R), not gdeltFriction(S, R).

%% ---- who starts wars (2) -----------------------------------------------
%% WHY: the domain marks REVISIONIST powers as willing to initiate
%% disputes; a status-quo power opening a war is against type and pays.
%% Note what is exempt: revisionist initiators (that is their type), and
%% join_war (defending an ally is status-quo behaviour, hence the
%% warInitiation matcher rather than warEvent).

penalty((statusQuoInitiator, S, R, T), 2) :- warInitiation(S, R, T), not revisionist(S).

%% ---- great-power deterrence (8) ----------------------------------------
%% WHY: direct war between two major powers is the tail of tails —
%% deterrence between them is the strongest regularity the domain can
%% appeal to. The single heaviest weight: on its own it clears the
%% "possible" band (optimum +4) and lands the class in "tail risk", where
%% analysts still see it — labelled as what it is. Proxy routes (aid,
%% back_ally, join_war by the small ally) stay cheap by comparison, which
%% is exactly the real-world shape of great-power conflict.

penalty((greatPowerWar, S, R, T), 8) :- warEvent(S, R, T), majorPower(S), majorPower(R).

%% ---- extended deterrence: the ally shield (5) ---------------------------
%% WHY: initiating war against a country under a great power's
%% mutual-defence guarantee risks the guarantor's entry — after direct
%% major-major deterrence, the strongest regularity the domain can name
%% (no treaty ally of a great power has been attacked in the CAMEO era).
%% Weighted between the status-quo charge and major-major: alone it
%% clears the "possible" band; stacked with a cold start it is deep tail.
%%
%% HOW: charged on initiation only (warInitiation) — joining a standing war
%% against a shielded target is the shield already having FAILED, and the
%% join is priced by the dyad charges. Exempt: X = S (a country cannot
%% deter itself — attacking one's OWN ally is the warOnAlly charge below), and a
%% guarantor already at war with the attacker (the shield has engaged;
%% that standing war is priced by its own dyad's facts). One charge per
%% event however many guarantors match — the tag does not carry X.

penalty((allyShield, S, R, T), 5) :- warInitiation(S, R, T), initRelation("allied", R, X),
                         majorPower(X), X != S, not initRelation("in_conflict", S, X).

%% ---- punching up (3) ------------------------------------------------------
%% WHY: a non-major initiating war against a major power is deterred by
%% the target's sheer weight — rarer than the reverse (the domain's most
%% common war shape is major-on-minor and stays uncharged), but it does
%% happen (Georgia 2008, the Falklands), hence a moderate weight: alone
%% it reaches "possible", not "tail". Initiation only, like statusQuoInitiator/allyShield —
%% joining an ally's standing war against a major is defence, and the
%% dyad-level charges already price that world. Without this rule the
%% ally-shield charge above would make "attack the great power itself"
%% cheaper than "attack its shielded client" — exactly backwards.

penalty((punchingUp, S, R, T), 3) :- warInitiation(S, R, T), majorPower(R), not majorPower(S).

%% ---- war on one's own ally (8) ------------------------------------------
%% WHY: attacking a treaty ally is the sharpest against-type move the
%% mechanics allow — as grave as major-major war. It stacks with the
%% cold-start gradient (allies rarely open hostile), landing these
%% tellings in the deepest tail, where they stay enumerable: alliance
%% betrayals are precisely the low-probability/high-impact shape scenario
%% planning exists to surface.

penalty((warOnAlly, S, R, T), 8) :- warEvent(S, R, T), initRelation("allied", S, R).

%% ---- economic entanglement (2) -----------------------------------------
%% WHY: attacking a standing trading partner burns the attacker's own
%% economic stake; entanglement deters. The domain already SEVERS the tie
%% mechanically (the attack effect) and the narrator reports it — this
%% rule makes the severing priced, not just narrated.
%%
%% HOW: unlike the cold-start gradient (which deliberately prices the
%% journey from where the dyad STARTED), the tie is probed in the
%% PRE-state of the war event: a partnership forged mid-scenario deters
%% exactly like a standing one, and a tie already severed earlier in the
%% story has no stake left to burn. The initial state needs no separate
%% probe — the planner encoding exposes it as the T=0 state. Both fluent
%% directions hold by the domain's symmetry invariant, so one orientation
%% suffices.

partnersAt(A, B, T) :- holds(variable(("partners", A, B)), value(variable(("partners", A, B)), true), T).
penalty((tradePartnerWar, S, R, T), 2) :- warEvent(S, R, T), partnersAt(S, R, T-1).

%% ---- biting the feeding hand (4) ----------------------------------------
%% WHY: aid is the domain's strongest cooperative signal, and a standing
%% patronage relationship — in either direction — turning into war inside
%% one horizon is the least plausible reversal the mechanics allow. This
%% closed a real hole: "Borvia extends aid to Cedra ... Borvia's forces
%% cross the border into Cedra" enumerated as a LIKELY telling before the
%% charge existed (the trade-partner charge was blind to it while it read
%% the initial state, and nothing priced the aid history itself).
%%
%% HOW: aid/2 is directed and never deleted, so the standing relationship
%% is probed in both orientations against the war event's pre-state, like
%% tradePartnerWar. Patron attacking client and client attacking patron are equally
%% against type; one tag covers both, and it stacks with tradePartnerWar (aid
%% establishes the partners tie) by design.

standingAid(A, B, T) :- holds(variable(("aid", A, B)), value(variable(("aid", A, B)), true), T).
penalty((aidBetrayal, S, R, T), 4) :- warEvent(S, R, T), standingAid(S, R, T-1).
penalty((aidBetrayal, S, R, T), 4) :- warEvent(S, R, T), standingAid(R, S, T-1).

%% ---- observed dyad heat (2) --------------------------------------------
%% WHY: the initialState relations quantise the world onto a four-rung
%% ladder; the GDELT event stream is finer. Two dyads can both ground as
%% "neutral" while one is drifting cooperative (positive mean Goldstein)
%% and the other cool — war against the cooperative-leaning one is the
%% less plausible telling, and only the data can see the difference.
%%
%% HOW: the driver injects gdeltGold(a, b, G) facts from the grounding's
%% statistics sidecar, G = round(10 * mean Goldstein score) over the
%% lookback window (integers, because ASP does not do floats). goldstein/3
%% symmetrises the lookup like initRelation. Threshold G >= 10 is a mean score
%% of +1.0 — the grounder's own 'cooperative' calibration territory
%% (CAN-USA scored +1.87, CHN-USA +1.22). #defined keeps toy/snapshot
%% runs (no sidecar, no facts) grounding cleanly with the rule inert.
%%
%% gdeltFriction/2 is the same signal read the other way: G <= -10 (mean Goldstein
%% -1.0, IND-PAK's calibration territory) marks a dyad whose reported
%% events are already confrontational whatever the ladder says. It is not
%% a charge — it DISCOUNTS the cold-start gradient (see the cold rules
%% above): the confrontation the gradient would price is already
%% observably underway.

#defined gdeltGold/3.
goldstein(A, B, G) :- gdeltGold(A, B, G).
goldstein(A, B, G) :- gdeltGold(B, A, G).

penalty((gdeltWarm, S, R, T), 2) :- warEvent(S, R, T), goldstein(S, R, G), G >= 10.
gdeltFriction(A, B) :- goldstein(A, B, G), G <= -10.

%% Supplied by the compiled task / signature.lp.
#defined initialState/2.
#defined baseOf/2.
