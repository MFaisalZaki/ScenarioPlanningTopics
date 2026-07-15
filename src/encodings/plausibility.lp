%% Plausible representatives — ASP port of fbi_ext.cameo_soft_rules as weak
%% constraints, self-contained (action matching via baseOf/2 from
%% signature.lp, statics via initialState, economies via numval).
%%
%% Weak constraints never change what counts as different, only which
%% trajectories are optimal. NOTE the enumeration semantics under
%% #project + --opt-mode=optN: clingo enumerates the globally optimal
%% models modulo the signature projection — the plausible frontier.
%% A class whose best representative is costlier than the optimum is not
%% enumerated (that differs from the forbid-loop/MaxSMT semantics, which
%% returned every class priced by its own optimum). Run without this file
%% for full class coverage.
%%
%% Weights (all at one priority level, matching the single-objective
%% MaxSMT setup): backwards-aid 4, wartime-gift 3, divert-at-ally 3,
%% broke-sanctions 2, flip-flop 1. Timesteps: an action at T reads state
%% T-1, so the situational tests evaluate the pre-state.

allied0(A, B)   :- initialState(variable(("allied", A, B)), value(variable(("allied", A, B)), true)).
atWar(C, T)     :- holds(variable(("in_conflict", C, X)), value(variable(("in_conflict", C, X)), true), T).
econAt(C, E, T) :- numval(variable(("economy", C)), E, T).

%% ---- situational action penalties ------------------------------------

aidAt(S, R, T) :- occurs(action((N, S, R)), T),    baseOf(N, "provide_aid").
aidAt(S, R, T) :- occurs(action((N, S, R, _)), T), baseOf(N, "provide_aid").

% backwards-aid (4): patronage flows patron -> client, never up the gradient
:~ aidAt(S, R, T), econAt(S, ES, T-1), econAt(R, ER, T-1), ES <= ER. [4@1, bwa, S, R, T]
% wartime-gift (3): gifting a non-ally while your own war needs funding
:~ aidAt(S, R, T), not allied0(S, R), atWar(S, T-1). [3@1, wg, S, R, T]

sanctionBase("impose_sanctions"). sanctionBase("sanction_dependent"). sanctionBase("sanction_supplier").
sanctionAt(S, R, T) :- occurs(action((N, S, R)), T),    baseOf(N, B), sanctionBase(B).
sanctionAt(S, R, T) :- occurs(action((N, S, R, _)), T), baseOf(N, B), sanctionBase(B).

% broke-sanctions (2): imposing from an economy at or below the mobilize floor
:~ sanctionAt(S, R, T), econAt(S, ES, T-1), ES <= 2. [2@1, bs, S, R, T]

divertAt(S, R, T) :- occurs(action((N, S, R)), T),    baseOf(N, "divert").
divertAt(S, R, T) :- occurs(action((N, S, R, _)), T), baseOf(N, "divert").

% divert-at-ally (3): manufacturing a diversionary dispute with one's own ally
:~ divertAt(S, R, T), allied0(S, R). [3@1, da, S, R, T]

%% ---- flip-flop damping (1) --------------------------------------------
%% A dyad ENTERING a relation level it held at any earlier step — entering
%% means false at T-1, true at T; "earlier" stops at T-2 and includes the
%% initial state. One flare-and-settle arc pays once; a demand->negotiate->
%% demand oscillation pays per lap.

relLevel("neutral"). relLevel("tense"). relLevel("hostile").
relLevel("in_conflict"). relLevel("partners").

relTrue(N, A, B, T) :- holds(variable((N, A, B)), value(variable((N, A, B)), true), T),
                       relLevel(N), dyad(A, B).
enter(N, A, B, T) :- relTrue(N, A, B, T), not relTrue(N, A, B, T-1), time(T), T > 1.
heldEarlier(N, A, B, T) :- relTrue(N, A, B, T2), time(T), T2 <= T - 2, time(T2).
:~ enter(N, A, B, T), heldEarlier(N, A, B, T). [1@1, ff, N, A, B, T]

#defined dyad/2.
#defined baseOf/2.
#defined numval/3.
#defined initialState/2.
