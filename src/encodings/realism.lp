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
%% wars, status-quo aggressors, direct great-power wars, and wars against
%% one's own trading partners all drift out of the "likely" tier and into
%% "possible" / "tail risk" — still enumerable (tail risks are the point
%% of scenario planning!), no longer presented as the default story.
%%
%% HOW. Penalties are pen(Tag, Weight) atoms feeding plausibility.lp's
%% shared #minimize (see there for why reification instead of weak
%% constraints, and for the weight scale the tier bands are calibrated
%% against). They never change what counts as a distinct behaviour
%% class, only how plausible its best telling is. The rules stack by
%% design: a status-quo major power attacking a major-power trading
%% partner from a cold start collects every applicable charge.
%%
%% The dyad facts come from three sources, in increasing freshness:
%%   - initialState/2   — the world model's standing relations/traits;
%%   - gdeltGold/3      — optional, injected by the driver from the
%%                        grounding's statistics sidecar: the OBSERVED
%%                        event-signal warmth of each dyad (absent on toy
%%                        or snapshot-only runs, and everything degrades
%%                        gracefully to the initialState picture).

%% ---- initial-state probes (symmetric relations: match either order) ---
%% Relations are stored in both directions by the grounding, but probes
%% below look dyads up in whatever order the war event names them —
%% init0 normalises by matching either orientation. major0/revis0 read
%% the static one-argument traits.

init0(N, A, B) :- initialState(variable((N, A, B)), value(variable((N, A, B)), true)).
init0(N, A, B) :- initialState(variable((N, B, A)), value(variable((N, B, A)), true)).

major0(C) :- initialState(variable(("major_power", C)), value(variable(("major_power", C)), true)).
revis0(C) :- initialState(variable(("revisionist", C)), value(variable(("revisionist", C)), true)).

%% ---- war events (arities cover the or-branch compiled variants) -------
%% warAt: ANY war event on the dyad (S attacks/strikes/joins-against R) —
%% the subject of the dyad-level charges. initWarAt: war INITIATION only
%% (attack/strike); join_war is excluded there because joining an ally's
%% standing war is defensive — the initiator charge belongs to whoever
%% started it. Matching by baseOf across three occurs-arities, exactly as
%% in signature.lp's arc rules.

warBase("attack"). warBase("strike"). warBase("join_war").
warAt(S, R, T) :- occurs(action((N, S, R)), T),       baseOf(N, B), warBase(B).
warAt(S, R, T) :- occurs(action((N, S, R, _)), T),    baseOf(N, B), warBase(B).
warAt(S, R, T) :- occurs(action((N, S, R, _, _)), T), baseOf(N, B), warBase(B).

initBase("attack"). initBase("strike").
initWarAt(S, R, T) :- occurs(action((N, S, R)), T),       baseOf(N, B), initBase(B).
initWarAt(S, R, T) :- occurs(action((N, S, R, _)), T),    baseOf(N, B), initBase(B).
initWarAt(S, R, T) :- occurs(action((N, S, R, _, _)), T), baseOf(N, B), initBase(B).

%% ---- cold-start gradient (3 per missing rung) --------------------------
%% WHY: wars between countries that were at peace a week ago are rarer
%% than flare-ups of standing confrontations, and the more diplomatic
%% distance a dyad had to cover inside one horizon, the less likely the
%% telling. The charge prices the JOURNEY by where the dyad STARTED:
%% opened hostile or already at war +0 (the confrontation predates the
%% scenario), opened tense +3 (one rung climbed), opened neutral +6
%% (the full ladder inside the window).
%%
%% HOW: hot0/warm0 classify the dyad's initial level; the two pen rules
%% have mutually exclusive bodies (warm0 vs not warm0, both under
%% not hot0), so exactly one charge fires per war event on a non-hot
%% dyad. Charged per event: a dyad attacked twice from a cold start pays
%% twice — a flare, settle, re-flare arc is doubly odd.

hot0(A, B)  :- init0("hostile", A, B).
hot0(A, B)  :- init0("in_conflict", A, B).
warm0(A, B) :- init0("tense", A, B).

pen((cold, S, R, T), 3) :- warAt(S, R, T), not hot0(S, R), warm0(S, R).
pen((cold, S, R, T), 6) :- warAt(S, R, T), not hot0(S, R), not warm0(S, R).

%% ---- who starts wars (2) -----------------------------------------------
%% WHY: the domain marks REVISIONIST powers as willing to initiate
%% disputes; a status-quo power opening a war is against type and pays.
%% Note what is exempt: revisionist initiators (that is their type), and
%% join_war (defending an ally is status-quo behaviour, hence the
%% initWarAt matcher rather than warAt).

pen((sq, S, R, T), 2) :- initWarAt(S, R, T), not revis0(S).

%% ---- great-power deterrence (8) ----------------------------------------
%% WHY: direct war between two major powers is the tail of tails —
%% deterrence between them is the strongest regularity the domain can
%% appeal to. The single heaviest weight: on its own it clears the
%% "possible" band (optimum +4) and lands the class in "tail risk", where
%% analysts still see it — labelled as what it is. Proxy routes (aid,
%% back_ally, join_war by the small ally) stay cheap by comparison, which
%% is exactly the real-world shape of great-power conflict.

pen((mm, S, R, T), 8) :- warAt(S, R, T), major0(S), major0(R).

%% ---- economic entanglement (2) -----------------------------------------
%% WHY: attacking a standing trading partner burns the attacker's own
%% economic stake; entanglement deters. The domain already SEVERS the tie
%% mechanically (the attack effect) and the narrator reports it — this
%% rule makes the severing priced, not just narrated.

pen((tp, S, R, T), 2) :- warAt(S, R, T), init0("partners", S, R).

%% ---- observed dyad heat (2) --------------------------------------------
%% WHY: the initialState relations quantise the world onto a four-rung
%% ladder; the GDELT event stream is finer. Two dyads can both ground as
%% "neutral" while one is drifting cooperative (positive mean Goldstein)
%% and the other cool — war against the cooperative-leaning one is the
%% less plausible telling, and only the data can see the difference.
%%
%% HOW: the driver injects gdeltGold(a, b, G) facts from the grounding's
%% statistics sidecar, G = round(10 * mean Goldstein score) over the
%% lookback window (integers, because ASP does not do floats). gold/3
%% symmetrises the lookup like init0. Threshold G >= 10 is a mean score
%% of +1.0 — the grounder's own 'cooperative' calibration territory
%% (CAN-USA scored +1.87, CHN-USA +1.22). #defined keeps toy/snapshot
%% runs (no sidecar, no facts) grounding cleanly with the rule inert.

#defined gdeltGold/3.
gold(A, B, G) :- gdeltGold(A, B, G).
gold(A, B, G) :- gdeltGold(B, A, G).

pen((gw, S, R, T), 2) :- warAt(S, R, T), gold(S, R, G), G >= 10.

%% Supplied by the compiled task / signature.lp.
#defined initialState/2.
#defined baseOf/2.
