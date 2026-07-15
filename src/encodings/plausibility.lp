%% =====================================================================
%% plausibility.lp — situational plausibility costs + the pricing
%% machinery every cost layer shares.
%% =====================================================================
%%
%% THE IDEA. The hard layers (planning encoding, shape.lp, strata.lp)
%% decide what futures EXIST; they say nothing about which are worth an
%% analyst's attention. This file starts pricing them: each soft rule
%% recognises a move that is legal under the domain mechanics but
%% strategically odd, and charges a small integer cost. Costs never
%% change what counts as a distinct behaviour class (signature.lp owns
%% that); they only rank the TELLINGS — so the solver can prefer the most
%% plausible representative of each class and tier whole classes by how
%% plausible their best representative is. It is the ASP port of
%% fbi_ext.cameo_soft_rules, and it is self-contained: action matching
%% via baseOf/2 from signature.lp, statics via initialState/2, economies
%% via numval/3.
%%
%% HOW PRICING IS WIRED (read this before adding a rule). Penalties are
%% REIFIED as pen(Tag, Weight) atoms feeding one #minimize at a single
%% priority level (matching the single-objective MaxSMT setup), rather
%% than written as `:~` weak constraints. The reification is what the
%% driver's tiered enumeration needs: tiers are computed behind a HARD
%% cost ceiling (`:- total > b`), and only a #sum over reified penalty
%% atoms can express that ceiling — clasp's own `--opt-mode=enum,<b>`
%% bound proved unreliable under `--project`. Semantics are identical to
%% weak constraints: instances with the same tag tuple collapse to one
%% charge, distinct tuples add up.
%%
%% The weight scale (shared with realism.lp — keep new rules on it):
%% backwards-aid 4, wartime-gift 3, divert-at-ally 3, broke-sanctions 2,
%% flip-flop 1. The driver's tier bands (optimum +4 = possible, +12 =
%% tail risk) are calibrated against this scale: one moderate
%% implausibility keeps a class "possible", a grave one (or a stack)
%% pushes it to "tail risk".
%%
%% TIMESTEP CONVENTION: an action at T reads state T-1, so every
%% situational test below evaluates the PRE-state of the move.

%% ---- state probes ------------------------------------------------------
%% allied0 — the standing alliance table, from the initial state (static
%% in this domain). atWar — C is party to some conflict at T. econAt —
%% C's war-chest level at T, off the numeric-fluent projection numval/3.
allied0(A, B)   :- initialState(variable(("allied", A, B)), value(variable(("allied", A, B)), true)).
atWar(C, T)     :- holds(variable(("in_conflict", C, X)), value(variable(("in_conflict", C, X)), true), T).
econAt(C, E, T) :- numval(variable(("economy", C)), E, T).

%% ---- situational action penalties ------------------------------------

%% Aid events, matched by base name across the or-branch variants'
%% arities (same pattern for every action matcher in this file).
aidAt(S, R, T) :- occurs(action((N, S, R)), T),    baseOf(N, "provide_aid").
aidAt(S, R, T) :- occurs(action((N, S, R, _)), T), baseOf(N, "provide_aid").

% backwards-aid (4): patronage flows patron -> client, never up the gradient
%% WHY: in the domain's economy ladder, aid is a patron topping up a
%% client. A country gifting a RICHER-or-equal country is strategically
%% backwards (the heaviest weight here: nothing in the mechanics stops
%% it, but no analyst would narrate it with a straight face).
pen((bwa, S, R, T), 4) :- aidAt(S, R, T), econAt(S, ES, T-1), econAt(R, ER, T-1), ES <= ER.
% wartime-gift (3): gifting a non-ally while your own war needs funding
%% WHY: a belligerent's war chest is its endurance; draining it for a
%% country it has no alliance duty toward is odd. Allies are exempt —
%% funding an ally IS wartime behaviour.
pen((wg, S, R, T), 3) :- aidAt(S, R, T), not allied0(S, R), atWar(S, T-1).

%% Sanction events: all three variants (plain, dependent-severing,
%% supplier-severing) price alike here.
sanctionBase("impose_sanctions"). sanctionBase("sanction_dependent"). sanctionBase("sanction_supplier").
sanctionAt(S, R, T) :- occurs(action((N, S, R)), T),    baseOf(N, B), sanctionBase(B).
sanctionAt(S, R, T) :- occurs(action((N, S, R, _)), T), baseOf(N, B), sanctionBase(B).

% broke-sanctions (2): imposing from an economy at or below the mobilize floor
%% WHY: sanctions project economic power; a country at the domain's
%% war-footing floor (economy <= 2) has none to project. The retaliation
%% probe in the tests forces this move to prove the pricing plumbing.
pen((bs, S, R, T), 2) :- sanctionAt(S, R, T), econAt(S, ES, T-1), ES <= 2.

divertAt(S, R, T) :- occurs(action((N, S, R)), T),    baseOf(N, "divert").
divertAt(S, R, T) :- occurs(action((N, S, R, _)), T), baseOf(N, "divert").

% divert-at-ally (3): manufacturing a diversionary dispute with one's own ally
%% WHY: divert lets a leader under domestic pressure pick a foreign
%% quarrel; picking it with a treaty ally torches the alliance for a news
%% cycle — possible, but it should not be the default telling.
pen((da, S, R, T), 3) :- divertAt(S, R, T), allied0(S, R).

%% ---- flip-flop damping (1) --------------------------------------------
%% WHY: relations that oscillate (tense -> settled -> tense -> ...) read
%% as the planner gaming the no-vacuous-steps rule, not as geopolitics.
%% A dyad RE-ENTERING a relation level it already held is charged 1 per
%% re-entry: one flare-and-settle arc pays once; a demand -> negotiate ->
%% demand loop pays per lap.
%%
%% HOW: relTrue tracks the five levels per canonical dyad over time.
%% enter(N,A,B,T) fires when the level is true at T but was not at T-1 —
%% from T=2 up, because entering at T=1 from the initial state is just
%% the scenario starting to move. heldEarlier looks for the same level
%% at any T2 <= T-2: strictly before the immediate predecessor (else
%% "still holding" would read as re-entry), including the initial state.
%% Entering while heldEarlier = a return to somewhere the dyad has
%% already been.

relLevel("neutral"). relLevel("tense"). relLevel("hostile").
relLevel("in_conflict"). relLevel("partners").

relTrue(N, A, B, T) :- holds(variable((N, A, B)), value(variable((N, A, B)), true), T),
                       relLevel(N), dyad(A, B).
enter(N, A, B, T) :- relTrue(N, A, B, T), not relTrue(N, A, B, T-1), time(T), T > 1.
heldEarlier(N, A, B, T) :- relTrue(N, A, B, T2), time(T), T2 <= T - 2, time(T2).
pen((ff, N, A, B, T), 1) :- enter(N, A, B, T), heldEarlier(N, A, B, T).

%% The domestic strand has its own oscillator: protesting is deleted by
%% crackdown / concede / divert, but crackdown and divert leave the
%% underlying discontent in place, so protest -> crackdown -> protest
%% laps are legal, shape-valid (each step changes the world and leaves a
%% mark) and — before this rule — free: the planner could mine a restive
%% population for plot indefinitely. Same re-entry test as the relations
%% above, same 1-per-lap charge, same ff tag family (the tuple shapes
%% cannot collide: relation levels bind a canonical dyad, this binds a
%% population group and its country).

protTrue(P, G, T) :- holds(variable(("protesting", P, G)), value(variable(("protesting", P, G)), true), T).
protEnter(P, G, T) :- protTrue(P, G, T), not protTrue(P, G, T-1), time(T), T > 1.
protHeldEarlier(P, G, T) :- protTrue(P, G, T2), time(T), T2 <= T - 2, time(T2).
pen((ff, "protesting", P, G, T), 1) :- protEnter(P, G, T), protHeldEarlier(P, G, T).

%% ---- the objective and the tier ceiling --------------------------------
%% One #minimize over every pen/2 in the program — realism.lp's penalties
%% land in the same objective, so "cost" always means the single total.
%%
%% The band(b) part is the driver's hard cost ceiling for tiered
%% enumeration. It stays INERT until ASPDiversePlanner grounds it with a
%% concrete bound (multi-shot: `ctl.ground([('band', [b])])`) and flips
%% the activeBound(b) external on. With a bound active, models costing
%% more than b are UNSAT rather than merely suboptimal — which is what
%% makes "enumerate every class within optimum+gap" exact. The driver
%% activates at most one bound at a time and switches them off again
%% after each pass (plans()/class_count() run with all bounds off).

#minimize { W, T : pen(T, W) }.

%% Shown so the driver can read a model's cost off its penalty atoms even
%% in solves that ignore the objective (the all-futures path prices each
%% class by its banded witness instead of running an extra solve).
#show pen/2.

#program band(b).
#external activeBound(b).
:- activeBound(b), #sum { W, T : pen(T, W) } > b.

%% Supplied by signature.lp / the compiled task / the driver shim.
#defined dyad/2.
#defined baseOf/2.
#defined numval/3.
#defined initialState/2.
