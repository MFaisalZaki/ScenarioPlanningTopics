%% =====================================================================
%% strata.lp — severity strata: WHICH region of the outcome space this
%% run is exploring.
%% =====================================================================
%%
%% THE IDEA. Even with the behaviour signature deduplicating futures, one
%% unconstrained enumeration would hand back whatever classes the solver
%% reaches first — probably many small variations of one severity level.
%% Analysts want the portfolio spread across QUALITATIVELY different
%% outcomes: worlds that end in war, worlds that stay in crisis, worlds
%% that calm down. A stratum is a hard constraint on the FINAL state that
%% carves out one such family; the driver runs one enumeration per
%% stratum and unions the results.
%%
%% WHY HARD CONSTRAINTS, AND WHY THESE STRATA. The strata are designed to
%% PARTITION the final-state space (each final state satisfies exactly
%% one stratum of its scheme), so the union of per-stratum runs is
%% duplicate-free by construction — no cross-run bookkeeping, no shared
%% state between solver calls.
%%
%% Two schemes, chosen by the caller to fit the initial state:
%%   absolute — for an all-neutral start, classify where the world ends:
%%              war / crisis / calm.
%%   delta    — for a GDELT-grounded start (the world may already be at
%%              war), classify what CHANGED relative to the initial
%%              state: new_war / escalation / resolution / frozen.
%%
%% HOW THE STRATUM IS SELECTED. The active stratum arrives as a program
%% constant (`-c stratum=war`; the driver always passes one, `none`
%% disables stratification). The `stratum = war` guards below are
%% term-equality tests on that constant, so clingo prunes every inactive
%% stratum's constraint at GROUNDING time — a run never pays for the
%% strata it is not in.
%%
%% VOCABULARY: dyad/2 comes from signature.lp; initialState/2 and
%% holds/3 from the compiled task; `horizon` and `stratum` are
%% driver-supplied constants.

%% The escalation ladder, least to most severe, with numeric ranks —
%% the reference scale every stratum compares against.
ladder("neutral", 0). ladder("tense", 1). ladder("hostile", 2). ladder("in_conflict", 3).

%% ---- the dyad's initial severity level -------------------------------
%% initLevel(A, B, L): where the canonical dyad (A, B) STARTED on the ladder —
%% the reference point every delta stratum compares against.
%%
%% The #min aggregate scans the ladder top-down oddly on purpose: it
%% collects the ranks L of every ladder relation that holds initially for
%% the dyad, plus the sentinel 4 (higher than any real rank, supplied by
%% the bare `; 4` element so the aggregate is never empty). #min then
%% yields the LOWEST-ranked initial relation... which, because the domain
%% keeps exactly one ladder level true per dyad, is simply THE initial
%% level — and the sentinel only survives when no ladder relation holds
%% at all. That case is split below: M < 4 passes through, M = 4 becomes
%% neutral (rank 0), the domain's default.
initLevelRaw(A, B, M) :- dyad(A, B),
                    M = #min { L : ladder(N, L),
                               initialState(variable((N, A, B)), value(variable((N, A, B)), true)) ; 4 }.
initLevel(A, B, M) :- initLevelRaw(A, B, M), M < 4.
initLevel(A, B, 0) :- initLevelRaw(A, B, 4).

%% ---- final-state probes ----------------------------------------------
%% Which canonical dyads end in conflict / hostility at the horizon...
conflictDyadFinal(A, B) :- holds(variable(("in_conflict", A, B)), value(variable(("in_conflict", A, B)), true), horizon), dyad(A, B).
hostileDyadFinal(A, B)  :- holds(variable(("hostile", A, B)), value(variable(("hostile", A, B)), true), horizon), dyad(A, B).

%% ...and their existential projections ("some dyad ends at war").
conflictFinal :- conflictDyadFinal(A, B).
hostileFinal  :- hostileDyadFinal(A, B).

% ---- absolute strata ----
%% Read each integrity constraint as "this combination is forbidden":
%%   war    — forbidden to have NO conflict dyad: some war must stand at
%%            the end.
%%   crisis — forbidden to have a conflict dyad (that would be war), and
%%            forbidden to have no hostile dyad: hostility yes, war no.
%%   calm   — forbidden to have conflict or hostility: nothing above
%%            tense survives to the horizon.
%% Every final state lands in exactly one of the three: the scheme
%% partitions on (conflictFinal, hostileFinal).
:- stratum = war,    not conflictFinal.
:- stratum = crisis, conflictFinal.
:- stratum = crisis, not hostileFinal.
:- stratum = calm,   conflictFinal.
:- stratum = calm,   hostileFinal.

% ---- delta strata ----
%% The change detectors, all relative to initLevel:
%%   roseSome     — some dyad sits STRICTLY ABOVE its initial level at
%%                  the horizon (any tracked ladder relation with rank
%%                  L > M0 holding finally). Escalation happened
%%                  somewhere.
%%   newWarSome   — some dyad that did NOT start at war (M0 < 3) ends in
%%                  conflict: a war that is news, as opposed to an
%%                  inherited one.
%%   resolvedSome — some dyad that STARTED at war (M0 = 3) is no longer
%%                  in conflict at the end: a standing war ended.
roseSome :- initLevel(A, B, M0), ladder(N, L), L > M0,
            holds(variable((N, A, B)), value(variable((N, A, B)), true), horizon), dyad(A, B).
newWarSome   :- initLevel(A, B, M0), M0 < 3, conflictDyadFinal(A, B).
resolvedSome :- initLevel(A, B, 3), not conflictDyadFinal(A, B), dyad(A, B).

%% The four delta strata, again as forbidden combinations:
%%   new_war    — a fresh war MUST break out.
%%   escalation — things must get worse (roseSome) but WITHOUT a fresh
%%                war (that is new_war's territory).
%%   resolution — nothing may escalate anywhere, and some standing war
%%                must end.
%%   frozen     — nothing escalates, nothing resolves: the standing
%%                tensions endure as they are.
%% Partition argument: new_war and escalation split "roseSome" on whether
%% the rise reached a fresh war; resolution and frozen split "not
%% roseSome" on whether a standing war ended. Every final state satisfies
%% exactly one stratum, so per-stratum runs union without overlap.
:- stratum = new_war,    not newWarSome.
:- stratum = escalation, newWarSome.
:- stratum = escalation, not roseSome.
:- stratum = resolution, roseSome.
:- stratum = resolution, not resolvedSome.
:- stratum = frozen,     roseSome.
:- stratum = frozen,     resolvedSome.

%% Supplied by signature.lp / the compiled task; declared so a stand-alone
%% grounding of this file does not warn.
#defined dyad/2.
#defined initialState/2.
