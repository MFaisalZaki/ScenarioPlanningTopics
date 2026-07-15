%% Plausible representatives — ASP port of fbi_ext.cameo_soft_rules,
%% self-contained (action matching via baseOf/2 from signature.lp, statics
%% via initialState, economies via numval).
%%
%% Penalties are reified as pen(Tag, Weight) atoms feeding one #minimize
%% (single objective, matching the MaxSMT setup) instead of weak
%% constraints: the driver's tiered enumeration needs a HARD cost ceiling
%% (`band(b)` part below), and `:- #sum{...} > b` can only see reified
%% penalties — clasp's own --opt-mode=enum bound is unreliable under
%% --project. Semantics are identical to weak constraints: same-tag
%% instances collapse, costs never change what counts as a distinct
%% behaviour class, only which trajectories are optimal.
%%
%% Weights: backwards-aid 4, wartime-gift 3, divert-at-ally 3,
%% broke-sanctions 2, flip-flop 1 (realism.lp adds the war-event tier on
%% the same scale). Timesteps: an action at T reads state T-1, so the
%% situational tests evaluate the pre-state.

allied0(A, B)   :- initialState(variable(("allied", A, B)), value(variable(("allied", A, B)), true)).
atWar(C, T)     :- holds(variable(("in_conflict", C, X)), value(variable(("in_conflict", C, X)), true), T).
econAt(C, E, T) :- numval(variable(("economy", C)), E, T).

%% ---- situational action penalties ------------------------------------

aidAt(S, R, T) :- occurs(action((N, S, R)), T),    baseOf(N, "provide_aid").
aidAt(S, R, T) :- occurs(action((N, S, R, _)), T), baseOf(N, "provide_aid").

% backwards-aid (4): patronage flows patron -> client, never up the gradient
pen((bwa, S, R, T), 4) :- aidAt(S, R, T), econAt(S, ES, T-1), econAt(R, ER, T-1), ES <= ER.
% wartime-gift (3): gifting a non-ally while your own war needs funding
pen((wg, S, R, T), 3) :- aidAt(S, R, T), not allied0(S, R), atWar(S, T-1).

sanctionBase("impose_sanctions"). sanctionBase("sanction_dependent"). sanctionBase("sanction_supplier").
sanctionAt(S, R, T) :- occurs(action((N, S, R)), T),    baseOf(N, B), sanctionBase(B).
sanctionAt(S, R, T) :- occurs(action((N, S, R, _)), T), baseOf(N, B), sanctionBase(B).

% broke-sanctions (2): imposing from an economy at or below the mobilize floor
pen((bs, S, R, T), 2) :- sanctionAt(S, R, T), econAt(S, ES, T-1), ES <= 2.

divertAt(S, R, T) :- occurs(action((N, S, R)), T),    baseOf(N, "divert").
divertAt(S, R, T) :- occurs(action((N, S, R, _)), T), baseOf(N, "divert").

% divert-at-ally (3): manufacturing a diversionary dispute with one's own ally
pen((da, S, R, T), 3) :- divertAt(S, R, T), allied0(S, R).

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
pen((ff, N, A, B, T), 1) :- enter(N, A, B, T), heldEarlier(N, A, B, T).

%% ---- the objective and the tier ceiling --------------------------------
%% One #minimize over every pen/2 (realism.lp's included). The band(b)
%% part is inert until the driver grounds it with concrete bounds and
%% flips activeBound(b): a hard cost ceiling for tiered enumeration.

#minimize { W, T : pen(T, W) }.

#program band(b).
#external activeBound(b).
:- activeBound(b), #sum { W, T : pen(T, W) } > b.

#defined dyad/2.
#defined baseOf/2.
#defined numval/3.
#defined initialState/2.
